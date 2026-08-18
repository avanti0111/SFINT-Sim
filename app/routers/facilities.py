# app/routers/facilities.py
"""Router for Facility CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas, database

router = APIRouter(prefix="/facilities", tags=["Facilities"])

@router.post("/", response_model=schemas.Facility)
def create_facility(facility: schemas.FacilityCreate, db: Session = Depends(database.get_db)):
    return crud.create_facility(db, facility)

@router.get("/{facility_id}", response_model=schemas.Facility)
def read_facility(facility_id: int, db: Session = Depends(database.get_db)):
    db_fac = crud.get_facility(db, facility_id)
    if not db_fac:
        raise HTTPException(status_code=404, detail="Facility not found")
    return db_fac

@router.put("/{facility_id}", response_model=schemas.Facility)
def update_facility(facility_id: int, facility: schemas.FacilityBase, db: Session = Depends(database.get_db)):
    db_fac = crud.update_facility(db, facility_id, facility)
    if not db_fac:
        raise HTTPException(status_code=404, detail="Facility not found")
    return db_fac

@router.delete("/{facility_id}")
def delete_facility(facility_id: int, db: Session = Depends(database.get_db)):
    crud.delete_facility(db, facility_id)
    return {"detail": "Facility deleted"}
