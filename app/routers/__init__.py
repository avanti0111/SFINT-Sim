# app/routers/__init__.py
"""Package initializer that imports all router modules for easy bulk import in app.main.
Each router is defined in its own file under app/routers.
"""

from . import specimens, transport_events, facilities, outcomes, route_profiles, interventions, risk, analytics
