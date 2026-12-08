from fastapi import APIRouter
from app.api.v1.endpoints import auth, observations, species, pollution, water_quality, sensors, habitats, projects, alerts, geo, analytics, admin, documents

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(observations.router)
api_router.include_router(species.router)
api_router.include_router(pollution.router)
api_router.include_router(water_quality.router)
api_router.include_router(sensors.router)
api_router.include_router(habitats.router)
api_router.include_router(projects.router)
api_router.include_router(alerts.router)
api_router.include_router(geo.router)
api_router.include_router(analytics.router)
api_router.include_router(admin.router)
api_router.include_router(documents.router)
