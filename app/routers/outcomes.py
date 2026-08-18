# app/routers/outcomes.py
"""Router for Outcome CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas, database

router = APIRouter(prefix="/outcomes", tags=["Outcomes"])

@router.post("/", response_model=schemas.Outcome)
def create_outcome(outcome: schemas.OutcomeCreate, db: Session = Depends(database.get_db)):
    return crud.create_outcome(db, outcome)

@router.get("/{specimen_id}", response_model=schemas.Outcome)
def read_outcome(specimen_id: str, db: Session = Depends(database.get_db)):
    db_out = crud.get_outcome(db, specimen_id)
    if not db_out:
        raise HTTPException(status_code=404, detail="Outcome not found")
    return db_out
