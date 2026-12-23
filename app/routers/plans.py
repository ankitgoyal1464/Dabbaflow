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

@router.delete("/{plan_id}")
def delete_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(models.MealPlan).filter(models.MealPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    plan.is_active = False
    db.commit()
    return {"message": "Plan deleted"}

@router.put("/{plan_id}")
def update_plan(plan_id: int, data: schemas.PlanCreate, db: Session = Depends(get_db)):
    plan = db.query(models.MealPlan).filter(models.MealPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    plan.title = data.title
    plan.description = data.description
    plan.price = data.price
    plan.is_active = data.is_active
    db.commit()
    db.refresh(plan)
    return plan