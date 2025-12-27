from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

sys.path.append(os.path.dirname(__file__))

from database import init_database
from api import users, checkin, leaderboard, stats

app = FastAPI(
    title="Meaningless Check-in System",
    description="A minimalist check-in system with no extra rewards",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(users.router)
app.include_router(checkin.router)
app.include_router(leaderboard.router)
app.include_router(stats.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_database()
    print("Database initialized successfully")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Meaningless Check-in System",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
