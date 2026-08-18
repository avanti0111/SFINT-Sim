# app/routers/transport_events.py
"""Router for TransportEvent CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import crud, schemas, database

router = APIRouter(prefix="/transport_events", tags=["TransportEvents"])

@router.get("/", response_model=List[schemas.TransportEvent])
def read_events(limit: int = 10, db: Session = Depends(database.get_db)):
    # Since crud.py might not have get_transport_events, we'll query it directly here
    from .. import models
    return db.query(models.TransportEvent).order_by(models.TransportEvent.timestamp.desc()).limit(limit).all()

@router.post("/", response_model=schemas.TransportEvent)
def create_event(event: schemas.TransportEventCreate, db: Session = Depends(database.get_db)):
    return crud.create_transport_event(db, event)

@router.get("/{event_id}", response_model=schemas.TransportEvent)
def read_event(event_id: int, db: Session = Depends(database.get_db)):
    db_event = crud.get_transport_event(db, event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Transport event not found")
    return db_event
