from fastapi import APIRouter
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

router = APIRouter(tags=["static"])

# Get the frontend directory path (it's in the root directory, not in app)
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "frontend")

# Check if frontend directory exists
if not os.path.exists(frontend_dir):
    print(f"Frontend directory not found at: {frontend_dir}")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Available directories: {os.listdir('.')}")

# Mount static files
static_files = StaticFiles(directory=frontend_dir)

# Add static file routes
router.mount("/static", static_files, name="static")


@router.get("/app")
async def serve_app():
    """Serve the main application HTML file"""
    app_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(app_file):
        return FileResponse(app_file)
    else:
        return {"error": f"Frontend files not found. Looking for: {app_file}"}


@router.get("/")
async def redirect_to_app():
    """Redirect root to the app"""
    return {"message": "Long Love API", "app_url": "/app"}
