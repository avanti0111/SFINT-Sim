# app/schemas.py
"""Pydantic schemas for request/response validation in the FastAPI API.
Only a subset is defined for brevity; additional fields can be added as needed.
"""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel

# Facility
class FacilityBase(BaseModel):
    name: str
    type: str  # collection_center or lab
    operating_hours: Optional[str] = None

class FacilityCreate(FacilityBase):
    pass

class Facility(FacilityBase):
    facility_id: int

    class Config:
        orm_mode = True

# RouteProfile
class RouteProfileBase(BaseModel):
    avg_transit_time: float
    rejection_rate: float
    notes: Optional[str] = None

class RouteProfileCreate(RouteProfileBase):
    pass

class RouteProfile(RouteProfileBase):
    route_id: int

    class Config:
        orm_mode = True

# Specimen
class SpecimenBase(BaseModel):
    specimen_id: str
    sample_type: str
    collection_time: datetime
    source_facility_id: int
    destination_lab_id: int
    status: str

class SpecimenCreate(BaseModel):
    sample_type: str
    collection_time: datetime
    source_facility_id: int
    destination_lab_id: int
    status: str = "pending"

class SpecimenUpdate(BaseModel):
    status: Optional[str] = None

class Specimen(SpecimenBase):
    class Config:
        orm_mode = True

# TransportEvent
class TransportEventBase(BaseModel):
    specimen_id: str
    timestamp: datetime
    route_id: int
    handler_id: Optional[str] = None
    temperature: Optional[float] = None
    event_type: str

class TransportEventCreate(TransportEventBase):
    pass

class TransportEvent(TransportEventBase):
    event_id: int

    class Config:
        orm_mode = True

# Outcome
class OutcomeBase(BaseModel):
    specimen_id: str
    result: str
    reason_code: Optional[str] = None
    processing_timestamp: datetime

class OutcomeCreate(OutcomeBase):
    pass

class Outcome(OutcomeBase):
    class Config:
        orm_mode = True

# Intervention
class InterventionBase(BaseModel):
    specimen_id: str
    type: str
    status: str
    human_approved: bool = False
    resulting_outcome: Optional[str] = None

class InterventionCreate(InterventionBase):
    pass

class Intervention(InterventionBase):
    intervention_id: int

    class Config:
        orm_mode = True
