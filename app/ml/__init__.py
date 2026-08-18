# app/ml/__init__.py
"""Simple ML stub for risk prediction.
In Phase 3 this will be replaced with a trained scikit‑learn model.
For now we return a random risk score and dummy feature contributions.
"""
import random

def predict_risk(specimen):
    """Return a tuple (risk_score, top_factors, recommended_action).
    * risk_score – float between 0 and 1
    * top_factors – list of dicts with 'factor' and 'weight'
    * recommended_action – string describing an intervention suggestion
    """
    # Dummy logic: higher risk for longer transit times (simulated via specimen.status)
    base = random.uniform(0, 1)
    risk_score = round(min(base + (0.2 if specimen.status == "in_transit" else 0), 1), 2)
    factors = [
        {"factor": "transit_time", "weight": round(risk_score * 0.6, 2)},
        {"factor": "route_risk", "weight": round(risk_score * 0.4, 2)},
    ]
    action = "alert" if risk_score > 0.5 else "monitor"
    return risk_score, factors, action
