# app/routers/route_profiles.py
"""Router for RouteProfile CRUD operations."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas, database

router = APIRouter(prefix="/route_profiles", tags=["RouteProfiles"])

@router.post("/", response_model=schemas.RouteProfile)
def create_route(route: schemas.RouteProfileCreate, db: Session = Depends(database.get_db)):
    db_route = models.RouteProfile(**route.dict())
    db.add(db_route)
    db.commit()
    db.refresh(db_route)
    return db_route

@router.get("/{route_id}", response_model=schemas.RouteProfile)
def read_route(route_id: int, db: Session = Depends(database.get_db)):
    db_route = db.query(models.RouteProfile).filter(models.RouteProfile.route_id == route_id).first()
    if not db_route:
        raise HTTPException(status_code=404, detail="RouteProfile not found")
    return db_route
