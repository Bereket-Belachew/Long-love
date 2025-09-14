# Import all route modules for easy access
from . import health
from . import ai
from . import calendar
from . import messages
from . import auth
from . import relationships
from . import websocket
from . import static

__all__ = [
    "health",
    "ai",
    "calendar", 
    "messages",
    "auth",
    "relationships",
    "websocket",
    "static",
]
