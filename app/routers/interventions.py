# app/routers/interventions.py
"""Router for Intervention CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas, database, models

router = APIRouter(prefix="/interventions", tags=["Interventions"])

@router.post("/", response_model=schemas.Intervention)
def create_intervention(intr: schemas.InterventionCreate, db: Session = Depends(database.get_db)):
    return crud.create_intervention(db, intr)

@router.get("/{intervention_id}", response_model=schemas.Intervention)
def read_intervention(intervention_id: int, db: Session = Depends(database.get_db)):
    db_intr = crud.get_intervention(db, intervention_id)
    if not db_intr:
        raise HTTPException(status_code=404, detail="Intervention not found")
    return db_intr

@router.post("/{intervention_id}/approve", response_model=schemas.Intervention)
def approve_intervention(intervention_id: int, db: Session = Depends(database.get_db)):
    db_intr = crud.approve_intervention(db, intervention_id)
    if not db_intr:
        raise HTTPException(status_code=404, detail="Intervention not found")
    return db_intr
