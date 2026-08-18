# app/main.py
"""FastAPI application entry point.
Registers routers for all entities and starts the API.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base

# Import routers
from .routers import specimens, transport_events, facilities, outcomes, route_profiles, interventions, risk, analytics

# Create tables (if they do not exist)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Specimen Failure Intelligence Network API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(facilities.router)
app.include_router(route_profiles.router)
app.include_router(specimens.router)
app.include_router(transport_events.router)
app.include_router(outcomes.router)
app.include_router(interventions.router)
app.include_router(risk.router)
app.include_router(analytics.router)
