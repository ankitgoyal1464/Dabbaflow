from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from .database import Base, engine, get_db

from .routers import plans, subscriptions, deliveries, users, kitchens
from . import schemas, models

Base.metadata.create_all(bind=engine)
app = FastAPI(title="DabbaFlow API", version="1.0.0")
app.include_router(plans.router)
app.include_router(subscriptions.router)
app.include_router(deliveries.router)
app.include_router(users.router)
app.include_router(kitchens.router)

@app.get("/")
def root():
    return {"service": "DabbaFlow", "docs": "/docs"}

@app.post("/users/", response_model=schemas.UserOut, status_code=201)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    u = models.User(**payload.model_dump())
    db.add(u); db.commit(); db.refresh(u)
    return u