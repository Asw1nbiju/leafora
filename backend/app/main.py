from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401  (registers all tables)
from app.database import Base, engine
from app.routers import auth, plots

# Creates missing tables on startup. Switch to Alembic migrations once the schema settles.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Leafora API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(plots.router)


@app.get("/", tags=["health"])
def health():
    return {"app": "Leafora API", "status": "ok"}
