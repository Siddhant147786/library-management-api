from fastapi import FastAPI
from database import engine, Base
from routers import auth, books, users, issues

# This creates all tables in the database automatically
# if they don't already exist
# It reads our models.py and creates the matching tables
Base.metadata.create_all(bind=engine)

# Create the FastAPI app instance
app = FastAPI(
    title="Library Management System",
    description="A complete API for managing a library with JWT authentication",
    version="1.0.0"
)

# ─── INCLUDE ROUTERS ─────────────────────────────────────
# Each router handles a group of related endpoints
# We connect them all to the main app here
app.include_router(auth.router)
app.include_router(books.router)
app.include_router(users.router)
app.include_router(issues.router)

# ─── ROOT ENDPOINT ───────────────────────────────────────
@app.get("/")
def root():
    return {
        "message": "Library Management API is running ✅",
        "docs": "Visit /docs to see all endpoints"
    }