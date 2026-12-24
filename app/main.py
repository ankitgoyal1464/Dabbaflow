from fastapi import FastAPI
from .database import Base, engine
from .routers import plans, subscriptions, deliveries, users, kitchens, menu, payments, delivery_status
from . import schemas, models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DabbaFlow API", version="1.0.0")

app.include_router(plans.router)
app.include_router(subscriptions.router)
app.include_router(deliveries.router)
app.include_router(users.router)
app.include_router(kitchens.router)
app.include_router(menu.router)
app.include_router(payments.router)
app.include_router(delivery_status.router)

@app.get("/")
def root():
    return {"service": "DabbaFlow", "docs": "/docs"}