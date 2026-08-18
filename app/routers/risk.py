# app/routers/risk.py
"""Router for risk prediction endpoint.
Currently uses a stub ML implementation that returns a random risk score and dummy factors.
"""

import random
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, database, ml

router = APIRouter(prefix="/specimens", tags=["Risk Prediction"])

@router.get("/{specimen_id}/risk")
def get_risk(specimen_id: str, db: Session = Depends(database.get_db)):
    specimen = db.query(models.Specimen).filter(models.Specimen.specimen_id == specimen_id).first()
    if not specimen:
        raise HTTPException(status_code=404, detail="Specimen not found")
    # Use ML stub for now
    risk_score, factors, action = ml.predict_risk(specimen)
    return {
        "risk_score": risk_score,
        "top_contributing_factors": factors,
        "recommended_action": action,
    }
