# app/routers/specimens.py
"""FastAPI router for Specimen CRUD operations.
Endpoints:
- POST /specimens/      : create a new specimen
- GET  /specimens/{id}  : retrieve a specimen
- PUT  /specimens/{id}  : update specimen status
- DELETE /specimens/{id}: delete a specimen
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas, models, database

router = APIRouter(prefix="/specimens", tags=["Specimens"])

@router.post("/", response_model=schemas.Specimen)
def create_specimen(specimen: schemas.SpecimenCreate, db: Session = Depends(database.get_db)):
    return crud.create_specimen(db, specimen)

@router.get("/{specimen_id}", response_model=schemas.Specimen)
def read_specimen(specimen_id: str, db: Session = Depends(database.get_db)):
    db_specimen = crud.get_specimen(db, specimen_id)
    if not db_specimen:
        raise HTTPException(status_code=404, detail="Specimen not found")
    return db_specimen

@router.put("/{specimen_id}", response_model=schemas.Specimen)
def update_specimen(specimen_id: str, specimen: schemas.SpecimenUpdate, db: Session = Depends(database.get_db)):
    db_spec = crud.update_specimen(db, specimen_id, specimen)
    if not db_spec:
        raise HTTPException(status_code=404, detail="Specimen not found")
    return db_spec

@router.delete("/{specimen_id}")
def delete_specimen(specimen_id: str, db: Session = Depends(database.get_db)):
    crud.delete_specimen(db, specimen_id)
    return {"detail": "Specimen deleted"}
