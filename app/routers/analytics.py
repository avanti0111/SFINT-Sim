# app/routers/analytics.py
"""Router for simple analytics endpoints.
Provides rejection rates grouped by route, facility, or sample_type.
Implemented using SQLAlchemy ORM for reliability with SQLite/Postgres.
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List

from .. import database, models

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/rejection_rates")
def rejection_rates(
    group_by: str = Query("route", pattern="^(route|facility|sample_type)$"),
    db: Session = Depends(database.get_db),
):
    if group_by == "route":
        # Join TransportEvent -> RouteProfile and Outcome via Specimen
        stmt = (
            db.query(
                models.RouteProfile.route_id.label("group"),
                func.count(models.Specimen.specimen_id).label("total"),
                func.sum(case((models.Outcome.result == "rejected", 1), else_=0)).label("rejected"),
            )
            .join(models.TransportEvent, models.TransportEvent.route_id == models.RouteProfile.route_id)
            .join(models.Specimen, models.Specimen.specimen_id == models.TransportEvent.specimen_id)
            .join(models.Outcome, models.Outcome.specimen_id == models.Specimen.specimen_id)
            .group_by(models.RouteProfile.route_id)
        )
    elif group_by == "facility":
        stmt = (
            db.query(
                models.Facility.facility_id.label("group"),
                func.count(models.Specimen.specimen_id).label("total"),
                func.sum(case((models.Outcome.result == "rejected", 1), else_=0)).label("rejected"),
            )
            .join(models.Specimen, models.Specimen.source_facility_id == models.Facility.facility_id)
            .join(models.Outcome, models.Outcome.specimen_id == models.Specimen.specimen_id)
            .group_by(models.Facility.facility_id)
        )
    elif group_by == "sample_type":
        stmt = (
            db.query(
                models.Specimen.sample_type.label("group"),
                func.count(models.Specimen.specimen_id).label("total"),
                func.sum(case((models.Outcome.result == "rejected", 1), else_=0)).label("rejected"),
            )
            .join(models.Outcome, models.Outcome.specimen_id == models.Specimen.specimen_id)
            .group_by(models.Specimen.sample_type)
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported group_by value")

    rows = stmt.all()
    return [
        {
            "group": row.group,
            "total": row.total,
            "rejected": row.rejected,
            "rejection_rate": (row.rejected / row.total) if row.total else 0,
        }
        for row in rows
    ]

@router.get("/specimen-outcomes-summary")
def specimen_outcomes_summary(db: Session = Depends(database.get_db)):
    # Total specimens
    total = db.query(func.count(models.Specimen.specimen_id)).scalar() or 0
    
    # Outcomes breakdown
    outcomes = db.query(models.Outcome.result, func.count(models.Outcome.result)).group_by(models.Outcome.result).all()
    breakdown = {result: count for result, count in outcomes}
    
    accepted = breakdown.get("accepted", 0)
    rejected = breakdown.get("rejected", 0)
    delayed = breakdown.get("delayed", 0)
    
    overall_rejection_rate = (rejected / total) if total > 0 else 0
    
    return {
        "total_specimens": total,
        "overall_rejection_rate": overall_rejection_rate,
        "breakdown": {
            "accepted": accepted,
            "rejected": rejected,
            "delayed": delayed
        }
    }

