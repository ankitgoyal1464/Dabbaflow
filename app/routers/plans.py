from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/plans", tags=["Plans"])

@router.post("/", response_model=schemas.PlanOut, status_code=201)
def create_plan(payload: schemas.PlanCreate, db: Session = Depends(get_db)):
    kitchen = db.query(models.User).filter(models.User.id == payload.kitchen_id).first()
    if not kitchen or kitchen.role != models.Role.KITCHEN:
        raise HTTPException(400, "kitchen_id must be a KITCHEN user")
    plan = models.MealPlan(**payload.model_dump())
    db.add(plan); db.commit(); db.refresh(plan)
    return plan

@router.get("/", response_model=List[schemas.PlanOut])
def list_plans(pincode: Optional[str] = None, diet_type: Optional[models.DietType] = None, max_price: Optional[Decimal] = None, db: Session = Depends(get_db)):
    q = db.query(models.MealPlan).filter(models.MealPlan.is_active == True)
    if pincode: q = q.filter(models.MealPlan.pincode == pincode)
    if diet_type: q = q.filter(models.MealPlan.diet_type == diet_type)
    if max_price is not None: q = q.filter(models.MealPlan.price <= max_price)
    return q.all()