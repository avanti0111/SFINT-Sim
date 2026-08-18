# Synthetic Data Generator for Specimen Failure Intelligence Network (SFINT)
# This script creates a SQLite database (sfint.db) compatible with PostgreSQL schema
# and populates it with synthetic data for demo purposes.
# NOTE: ALL DATA IS SIMULATED. No real PII is used.

import random
import uuid
from datetime import datetime, timedelta

from sqlalchemy import (Column, DateTime, Float, ForeignKey, Integer, String,
                        Boolean, create_engine, Enum, Table)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

# ---- Models (Postgres-compatible) ----

class Facility(Base):
    __tablename__ = "facilities"
    facility_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # collection_center or lab
    operating_hours = Column(String, nullable=True)

class RouteProfile(Base):
    __tablename__ = "route_profiles"
    route_id = Column(Integer, primary_key=True, autoincrement=True)
    avg_transit_time = Column(Float, nullable=False)  # hours
    rejection_rate = Column(Float, nullable=False)  # 0-1
    notes = Column(String, nullable=True)

class Specimen(Base):
    __tablename__ = "specimens"
    specimen_id = Column(String, primary_key=True)  # synthetic UUID string
    sample_type = Column(String, nullable=False)
    collection_time = Column(DateTime, nullable=False)
    source_facility_id = Column(Integer, ForeignKey("facilities.facility_id"))
    destination_lab_id = Column(Integer, ForeignKey("facilities.facility_id"))
    status = Column(String, nullable=False)  # pending | in_transit | completed

class TransportEvent(Base):
    __tablename__ = "transport_events"
    event_id = Column(Integer, primary_key=True, autoincrement=True)
    specimen_id = Column(String, ForeignKey("specimens.specimen_id"))
    timestamp = Column(DateTime, nullable=False)
    route_id = Column(Integer, ForeignKey("route_profiles.route_id"))
    handler_id = Column(String, nullable=True)
    temperature = Column(Float, nullable=True)
    event_type = Column(String, nullable=False)  # pickup, in_transit, arrival

class Outcome(Base):
    __tablename__ = "outcomes"
    specimen_id = Column(String, ForeignKey("specimens.specimen_id"), primary_key=True)
    result = Column(String, nullable=False)  # accepted | rejected | delayed
    reason_code = Column(String, nullable=True)
    processing_timestamp = Column(DateTime, nullable=False)

class Intervention(Base):
    __tablename__ = "interventions"
    intervention_id = Column(Integer, primary_key=True, autoincrement=True)
    specimen_id = Column(String, ForeignKey("specimens.specimen_id"))
    type = Column(String, nullable=False)  # alert | reroute | priority | escalation
    status = Column(String, nullable=False)  # pending | completed
    human_approved = Column(Boolean, default=False)
    resulting_outcome = Column(String, nullable=True)

# ---- Synthetic Data Generation Helpers ----

SAMPLE_TYPES = ["blood", "urine", "tissue", "swab"]
COLLECTION_CENTERS = 50
LABS = 10
ROUTES = 20
SPECIMEN_COUNT = 5000

def random_timestamp(start: datetime, end: datetime) -> datetime:
    """Return a random datetime between start and end."""
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)

def generate_facilities(session):
    # Collection centers
    for i in range(1, COLLECTION_CENTERS + 1):
        facility = Facility(
            name=f"Collection Center {i}",
            type="collection_center",
            operating_hours="08:00-18:00",
        )
        session.add(facility)
    # Labs
    for i in range(1, LABS + 1):
        facility = Facility(
            name=f"Lab {i}",
            type="lab",
            operating_hours="09:00-19:00",
        )
        session.add(facility)
    session.commit()
    print(f"Created {COLLECTION_CENTERS} collection centers and {LABS} labs.")

def generate_routes(session):
    for i in range(1, ROUTES + 1):
        avg_time = random.uniform(1, 12)  # hours
        # Simulate that some routes are riskier
        rejection_rate = random.uniform(0.01, 0.2)
        notes = f"Route {i} notes"
        route = RouteProfile(
            avg_transit_time=avg_time,
            rejection_rate=rejection_rate,
            notes=notes,
        )
        session.add(route)
    session.commit()
    print(f"Created {ROUTES} route profiles.")

def generate_specimens(session):
    # Get facility ids
    collection_ids = [f.facility_id for f in session.query(Facility).filter_by(type="collection_center").all()]
    lab_ids = [f.facility_id for f in session.query(Facility).filter_by(type="lab").all()]
    route_ids = [r.route_id for r in session.query(RouteProfile).all()]

    now = datetime.utcnow()
    for _ in range(SPECIMEN_COUNT):
        specimen_id = str(uuid.uuid4())
        sample_type = random.choice(SAMPLE_TYPES)
        collection_time = random_timestamp(now - timedelta(days=30), now)
        source_facility_id = random.choice(collection_ids)
        destination_lab_id = random.choice(lab_ids)
        status = "completed"  # we'll generate events that end up completed
        specimen = Specimen(
            specimen_id=specimen_id,
            sample_type=sample_type,
            collection_time=collection_time,
            source_facility_id=source_facility_id,
            destination_lab_id=destination_lab_id,
            status=status,
        )
        session.add(specimen)
        # Transport events (pick a route, simulate 2 events: pickup and arrival)
        route_id = random.choice(route_ids)
        # Pickup event
        pickup_time = collection_time + timedelta(hours=random.uniform(0.5, 2))
        pickup = TransportEvent(
            specimen_id=specimen_id,
            timestamp=pickup_time,
            route_id=route_id,
            handler_id=None,
            temperature=None,
            event_type="pickup",
        )
        session.add(pickup)
        # Arrival event (add transit time based on route avg +/- noise)
        route = session.query(RouteProfile).filter_by(route_id=route_id).one()
        transit = random.gauss(route.avg_transit_time, 1.0)
        transit = max(0.5, transit)  # cannot be negative
        arrival_time = pickup_time + timedelta(hours=transit)
        arrival = TransportEvent(
            specimen_id=specimen_id,
            timestamp=arrival_time,
            route_id=route_id,
            handler_id=None,
            temperature= random.uniform(2.0, 8.0) if random.random() < 0.2 else None,
            event_type="arrival",
        )
        session.add(arrival)
        # Determine outcome based on simple heuristic
        # Longer transit and higher route rejection increase risk
        base_prob = 0.05  # base rejection probability
        prob = base_prob + 0.02 * (transit / 12) + route.rejection_rate
        # Sample_type stability window: blood (max 8h), urine (6h), tissue (12h), swab (4h)
        stability = {"blood": 8, "urine": 6, "tissue": 12, "swab": 4}
        if transit > stability[sample_type]:
            prob += 0.15
        prob = min(prob, 0.9)
        outcome_result = "accepted"
        reason = None
        if random.random() < prob:
            # 70% chance rejected, else delayed
            outcome_result = "rejected" if random.random() < 0.7 else "delayed"
            reason = "transit_time_exceeded" if transit > stability[sample_type] else "route_risk"
        outcome = Outcome(
            specimen_id=specimen_id,
            result=outcome_result,
            reason_code=reason,
            processing_timestamp=arrival_time,
        )
        session.add(outcome)
    session.commit()
    print(f"Generated {SPECIMEN_COUNT} specimens with events and outcomes.")

def main():
    engine = create_engine("sqlite:///sfint.db", echo=False, future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    generate_facilities(session)
    generate_routes(session)
    generate_specimens(session)
    session.close()
    print("Synthetic data generation complete. Database: sfint.db")

if __name__ == "__main__":
    main()
