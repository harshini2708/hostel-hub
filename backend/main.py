from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from backend.config import settings
from backend.database import db
from backend.routers import (
    auth_router,
    menu_router,
    feedback_router,
    complaints_router,
    polls_router,
    suggestions_router,
    dashboard_router
)

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="HostelHub API",
    description="Smart Hostel Management System - REST API for Weekly Menu, Feedback, Complaints, Polls, Suggestions, and Admin Dashboard.",
    version="1.0.0"
)

# Enable CORS for local and cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

# Register routers
app.include_router(auth_router.router)
app.include_router(menu_router.router)
app.include_router(feedback_router.router)
app.include_router(complaints_router.router)
app.include_router(polls_router.router)
app.include_router(suggestions_router.router)
app.include_router(dashboard_router.router)

NO_CACHE_HEADERS = {
    "Cache-Control": "no-cache, no-store, must-revalidate",
    "Pragma": "no-cache",
    "Expires": "0",
}

# Serve Frontend Directly from the Server
@app.api_route("/", methods=["GET", "HEAD"], response_class=FileResponse)
async def serve_frontend():
    return FileResponse(BASE_DIR / "index.html", headers=NO_CACHE_HEADERS)

@app.api_route("/api.js", methods=["GET", "HEAD"], response_class=FileResponse)
async def serve_api_js():
    return FileResponse(BASE_DIR / "api.js", media_type="application/javascript", headers=NO_CACHE_HEADERS)

@app.get("/api/info")
async def api_info():
    return {
        "app": "HostelHub API",
        "status": "online",
        "database": "supabase" if db.use_supabase else "sqlite",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.api_route("/api/health", methods=["GET", "HEAD"])
async def health():
    return {
        "status": "healthy",
        "database": "supabase" if db.use_supabase else "sqlite"
    }

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", settings.PORT))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port)
