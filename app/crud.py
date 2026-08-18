# app/crud.py
"""Simple CRUD helper functions for the FastAPI backend.
Each function receives a SQLAlchemy Session and a Pydantic schema instance.
"""

from sqlalchemy.orm import Session
from . import models, schemas

# Facility CRUD
def get_facility(db: Session, facility_id: int):
    return db.query(models.Facility).filter(models.Facility.facility_id == facility_id).first()

def get_facilities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Facility).offset(skip).limit(limit).all()

def create_facility(db: Session, facility: schemas.FacilityCreate):
    db_facility = models.Facility(**facility.dict())
    db.add(db_facility)
    db.commit()
    db.refresh(db_facility)
    return db_facility

def update_facility(db: Session, facility_id: int, facility: schemas.FacilityBase):
    db_fac = get_facility(db, facility_id)
    if not db_fac:
        return None
    for field, value in facility.dict(exclude_unset=True).items():
        setattr(db_fac, field, value)
    db.commit()
    db.refresh(db_fac)
    return db_fac

def delete_facility(db: Session, facility_id: int):
    db_fac = get_facility(db, facility_id)
    if db_fac:
        db.delete(db_fac)
        db.commit()

# Specimen CRUD
def get_specimen(db: Session, specimen_id: str):
    return db.query(models.Specimen).filter(models.Specimen.specimen_id == specimen_id).first()

def create_specimen(db: Session, specimen: schemas.SpecimenCreate):
    # generate a UUID for specimen_id
    import uuid
    db_spec = models.Specimen(
        specimen_id=str(uuid.uuid4()),
        **specimen.dict()
    )
    db.add(db_spec)
    db.commit()
    db.refresh(db_spec)
    return db_spec

def update_specimen(db: Session, specimen_id: str, specimen: schemas.SpecimenUpdate):
    db_spec = get_specimen(db, specimen_id)
    if not db_spec:
        return None
    for field, value in specimen.dict(exclude_unset=True).items():
        setattr(db_spec, field, value)
    db.commit()
    db.refresh(db_spec)
    return db_spec

def delete_specimen(db: Session, specimen_id: str):
    db_spec = get_specimen(db, specimen_id)
    if db_spec:
        db.delete(db_spec)
        db.commit()

# TransportEvent CRUD
def get_transport_event(db: Session, event_id: int):
    return db.query(models.TransportEvent).filter(models.TransportEvent.event_id == event_id).first()

def create_transport_event(db: Session, event: schemas.TransportEventCreate):
    db_event = models.TransportEvent(**event.dict())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

# Outcome CRUD
def get_outcome(db: Session, specimen_id: str):
    return db.query(models.Outcome).filter(models.Outcome.specimen_id == specimen_id).first()

def create_outcome(db: Session, outcome: schemas.OutcomeCreate):
    db_out = models.Outcome(**outcome.dict())
    db.add(db_out)
    db.commit()
    db.refresh(db_out)
    return db_out

# Intervention CRUD
def get_intervention(db: Session, intervention_id: int):
    return db.query(models.Intervention).filter(models.Intervention.intervention_id == intervention_id).first()

def create_intervention(db: Session, intr: schemas.InterventionCreate):
    db_intr = models.Intervention(**intr.dict())
    db.add(db_intr)
    db.commit()
    db.refresh(db_intr)
    return db_intr

def approve_intervention(db: Session, intervention_id: int):
    intr = get_intervention(db, intervention_id)
    if intr:
        intr.human_approved = True
        intr.status = "completed"
        db.commit()
        db.refresh(intr)
    return intr
