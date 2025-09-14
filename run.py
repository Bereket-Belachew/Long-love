"""
Development server runner for the Long Love application.

This script provides an easy way to start the FastAPI development server
with hot reload enabled and proper configuration.
"""

import uvicorn
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

if __name__ == "__main__":
    # Run the FastAPI application with uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
