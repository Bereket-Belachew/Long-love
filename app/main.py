"""
Main FastAPI application entry point for the Long Love app.

This module initializes the FastAPI application with proper configuration,
middleware, and route registration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.config import settings
from app.routes import health, ai, calendar, auth, relationships, messages, websocket

# Initialize FastAPI application
app = FastAPI(
    title="Long Love",
    description="A comprehensive app for long-distance relationships with real-time messaging, AI features, and relationship management",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

# Include route modules
app.include_router(health.router, tags=["health"])
app.include_router(ai.router, tags=["ai"])
app.include_router(calendar.router, tags=["calendar"])
app.include_router(auth.router, tags=["authentication"])
app.include_router(relationships.router, tags=["relationships"])
app.include_router(messages.router, tags=["messages"])
app.include_router(websocket.router, tags=["websocket"])


@app.get("/")
async def root():
    """
    Root endpoint with basic application information.
    
    Returns:
        dict: Welcome message and API information
    """
    return {
        "message": "Welcome to Long Love - Interactive Long Distance Relationship App",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health",
        "app": "/app",
        "features": {
            "authentication": "/auth",
            "relationships": "/relationships",
            "messaging": "/messages",
            "websocket": "/ws",
            "ai": "/ai",
            "calendar": "/calendar",
            "frontend": "/app"
        },
        "new_features": {
            "user_registration": "Create accounts and authenticate users",
            "relationship_management": "Connect with your partner",
            "real_time_messaging": "WebSocket-based instant messaging",
            "ai_powered_messages": "Generate romantic messages with AI",
            "web_interface": "Beautiful frontend for easy interaction"
        }
    }


@app.get("/app")
async def serve_app():
    """Serve the main application HTML file"""
    app_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(app_file):
        from fastapi.responses import FileResponse
        return FileResponse(app_file)
    else:
        return {"error": f"Frontend files not found. Looking for: {app_file}"}


@app.get("/debug/users")
async def debug_users():
    """Debug endpoint to show all users"""
    from app.services.auth_service import auth_service
    return {
        "users": list(auth_service.users.values()),
        "count": len(auth_service.users)
    }

@app.get("/debug/relationships")
async def debug_relationships():
    """Debug endpoint to show all relationships"""
    from app.services.relationship_service import relationship_service
    return {
        "relationships": relationship_service.relationships,
        "invites": relationship_service.invites,
        "relationship_count": len(relationship_service.relationships),
        "invite_count": len(relationship_service.invites)
    }
