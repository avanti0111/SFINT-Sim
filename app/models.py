# app/models.py
"""SQLAlchemy ORM models for the SFINT prototype.
These definitions mirror the tables created by the synthetic data generator
and are compatible with both SQLite (demo) and PostgreSQL (production)."""

from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Facility(Base):
    __tablename__ = "facilities"
    facility_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # collection_center or lab
    operating_hours = Column(String, nullable=True)
    # relationships
    specimens_source = relationship("Specimen", back_populates="source_facility", foreign_keys="Specimen.source_facility_id")
    specimens_destination = relationship("Specimen", back_populates="destination_lab", foreign_keys="Specimen.destination_lab_id")

class RouteProfile(Base):
    __tablename__ = "route_profiles"
    route_id = Column(Integer, primary_key=True, autoincrement=True)
    avg_transit_time = Column(Float, nullable=False)  # hours
    rejection_rate = Column(Float, nullable=False)  # 0-1
    notes = Column(String, nullable=True)
    transport_events = relationship("TransportEvent", back_populates="route")

class Specimen(Base):
    __tablename__ = "specimens"
    specimen_id = Column(String, primary_key=True)  # synthetic UUID string
    sample_type = Column(String, nullable=False)
    collection_time = Column(DateTime, nullable=False)
    source_facility_id = Column(Integer, ForeignKey("facilities.facility_id"))
    destination_lab_id = Column(Integer, ForeignKey("facilities.facility_id"))
    status = Column(String, nullable=False)  # pending | in_transit | completed
    source_facility = relationship("Facility", back_populates="specimens_source", foreign_keys=[source_facility_id])
    destination_lab = relationship("Facility", back_populates="specimens_destination", foreign_keys=[destination_lab_id])
    transport_events = relationship("TransportEvent", back_populates="specimen")
    outcome = relationship("Outcome", uselist=False, back_populates="specimen")
    interventions = relationship("Intervention", back_populates="specimen")

class TransportEvent(Base):
    __tablename__ = "transport_events"
    event_id = Column(Integer, primary_key=True, autoincrement=True)
    specimen_id = Column(String, ForeignKey("specimens.specimen_id"))
    timestamp = Column(DateTime, nullable=False)
    route_id = Column(Integer, ForeignKey("route_profiles.route_id"))
    handler_id = Column(String, nullable=True)
    temperature = Column(Float, nullable=True)
    event_type = Column(String, nullable=False)  # pickup, in_transit, arrival
    specimen = relationship("Specimen", back_populates="transport_events")
    route = relationship("RouteProfile", back_populates="transport_events")

class Outcome(Base):
    __tablename__ = "outcomes"
    specimen_id = Column(String, ForeignKey("specimens.specimen_id"), primary_key=True)
    result = Column(String, nullable=False)  # accepted | rejected | delayed
    reason_code = Column(String, nullable=True)
    processing_timestamp = Column(DateTime, nullable=False)
    specimen = relationship("Specimen", back_populates="outcome")

class Intervention(Base):
    __tablename__ = "interventions"
    intervention_id = Column(Integer, primary_key=True, autoincrement=True)
    specimen_id = Column(String, ForeignKey("specimens.specimen_id"))
    type = Column(String, nullable=False)  # alert | reroute | priority | escalation
    status = Column(String, nullable=False)  # pending | completed
    human_approved = Column(Boolean, default=False)
    resulting_outcome = Column(String, nullable=True)
    specimen = relationship("Specimen", back_populates="interventions")
