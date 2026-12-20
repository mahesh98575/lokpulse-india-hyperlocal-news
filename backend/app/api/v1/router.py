from fastapi import APIRouter

from app.api.v1 import (
    audio,
    auth,
    bookmarks,
    editorial,
    health,
    issues,
    locations,
    news,
    notifications,
    sources,
    stories,
    users,
    verification,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(locations.router)
api_router.include_router(news.router)
api_router.include_router(stories.router)
api_router.include_router(verification.router)
api_router.include_router(bookmarks.router)
api_router.include_router(audio.router)
api_router.include_router(notifications.router)
api_router.include_router(sources.router)
api_router.include_router(editorial.router)
api_router.include_router(issues.router)
