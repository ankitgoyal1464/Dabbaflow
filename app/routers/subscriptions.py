from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])

@router.post("/", response_model=schemas.SubscriptionOut, status_code=201)
def create_subscription(payload: schemas.SubscriptionCreate, db: Session = Depends(get_db)):
    plan = db.query(models.MealPlan).filter(models.MealPlan.id == payload.plan_id).first()
    if not plan or not plan.is_active:
        raise HTTPException(404, "Plan not found or inactive")
    # Business Rule: No 2 ACTIVE same-slot subscriptions overlapping
    overlap = db.query(models.Subscription).filter(
        models.Subscription.user_id == payload.user_id,
        models.Subscription.status == models.SubStatus.ACTIVE,
        models.Subscription.meal_slot == payload.meal_slot,
        models.Subscription.start_date <= payload.end_date,
        models.Subscription.end_date >= payload.start_date,
    ).first()
    if overlap:
        raise HTTPException(400, f"User already has ACTIVE {payload.meal_slot} subscription {overlap.id} overlapping these dates")
    sub = models.Subscription(**payload.model_dump(), status=models.SubStatus.ACTIVE)
    db.add(sub); db.commit(); db.refresh(sub)
    return sub

@router.patch("/{sub_id}/pause", response_model=schemas.SubscriptionOut)
def pause_subscription(sub_id: int, payload: schemas.PauseCreate, db: Session = Depends(get_db)):
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub: raise HTTPException(404, "Subscription not found")
    if payload.end_date < payload.start_date:
        raise HTTPException(400, "end_date must be after start_date")
    db.add(models.SubscriptionPause(subscription_id=sub.id, start_date=payload.start_date, end_date=payload.end_date, reason=payload.reason))
    db.commit(); db.refresh(sub)
    return sub

@router.patch("/{sub_id}/resume", response_model=schemas.SubscriptionOut)
def resume_subscription(sub_id: int, db: Session = Depends(get_db)):
    sub = db.query(models.Subscription).filter(models.Subscription.id == sub_id).first()
    if not sub: raise HTTPException(404, "Subscription not found")
    db.query(models.SubscriptionPause).filter(models.SubscriptionPause.subscription_id == sub_id).delete()
    db.commit(); db.refresh(sub)
    return sub