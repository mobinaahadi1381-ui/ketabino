#!/usr/bin/env python3
"""
Combined Server for Ketabino - Single port serving both Frontend and API
"""
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Set working directory for database
os.chdir(Path(__file__).parent)

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

# Import everything from backend
from backend.database import engine, Base, get_db
from backend import models
from backend import schemas
from backend import auth as auth_module
from backend.routers import auth, users, books, authors, categories, borrows, favorites, reviews, notifications, admin
from backend.utils.recommendation import RecommendationEngine, ChatbotEngine
from backend.config import CORS_ORIGINS

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="کتابینو | Ketabino",
    description="سامانه مدیریت هوشمند کتابخانه",
    version="1.0.0"
)

# CORS - allow all for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Frontend path
FRONTEND_PATH = Path(__file__).parent / "frontend"

# Include all API routers
app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(books.router, prefix="/api")
app.include_router(authors.router, prefix="/api")
app.include_router(categories.router, prefix="/api")
app.include_router(borrows.router, prefix="/api")
app.include_router(favorites.router, prefix="/api")
app.include_router(reviews.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

# Additional API endpoints
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import Depends

# Recommendations
@app.get("/api/recommendations", response_model=dict)
async def get_recommendations(
    current_user: models.User = Depends(auth_module.get_current_user_required),
    db: Session = Depends(get_db)
):
    rec_engine = RecommendationEngine(db)
    books_list = rec_engine.get_recommendations_for_user(current_user.id)
    return {"books": books_list, "reason": "بر اساس علاقه‌مندی‌ها و تاریخچه مطالعه شما"}

@app.get("/api/trending")
async def get_trending_books(limit: int = 8, db: Session = Depends(get_db)):
    rec_engine = RecommendationEngine(db)
    return rec_engine.get_trending_books(limit=limit)

@app.post("/api/chatbot", response_model=schemas.ChatResponse)
async def chatbot(message: schemas.ChatMessage, db: Session = Depends(get_db)):
    chatbot_engine = ChatbotEngine(db)
    response, suggested_books = chatbot_engine.get_response(message.message)
    return schemas.ChatResponse(response=response, suggested_books=suggested_books)

# Publishers
from fastapi import APIRouter
publishers_router = APIRouter(prefix="/api/publishers")

@publishers_router.get("/")
def list_publishers(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    publishers = db.query(models.Publisher).offset(skip).limit(limit).all()
    return [{"id": p.id, "name": p.name, "book_count": len(p.books)} for p in publishers]

app.include_router(publishers_router)

# Serve frontend files
@app.get("/")
async def root():
    return FileResponse(str(FRONTEND_PATH / "index.html"))

@app.get("/books.html")
async def books_page():
    return FileResponse(str(FRONTEND_PATH / "books.html"))

@app.get("/login.html")
async def login_page():
    return FileResponse(str(FRONTEND_PATH / "login.html"))

@app.get("/admin.html")
async def admin_page():
    return FileResponse(str(FRONTEND_PATH / "admin.html"))

@app.get("/{path:path}")
async def serve_static(path: str):
    """Serve static files (CSS, JS, images)"""
    # Skip API paths
    if path.startswith("api/"):
        return RedirectResponse(url="/")
    
    file_path = FRONTEND_PATH / path
    if file_path.exists() and file_path.is_file():
        return FileResponse(str(file_path))
    
    # Fallback to index.html (SPA routing)
    return FileResponse(str(FRONTEND_PATH / "index.html"))

if __name__ == "__main__":
    print("🚀 کتابینو - Ketabino Server")
    print("🌐 http://0.0.0.0:3000")
    print("📚 API: http://0.0.0.0:3000/api")
    uvicorn.run(app, host="0.0.0.0", port=3000)
