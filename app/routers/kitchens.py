from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from typing import Optional
from ..database import get_db
from .. import models

router = APIRouter(prefix="/kitchens", tags=["Kitchens"])

@router.get("/{kitchen_id}/summary")
def kitchen_summary(kitchen_id: int, target_date: Optional[date] = None, db: Session = Depends(get_db)):
    target = target_date or date.today()
    rows = db.query(models.MealPlan.diet_type, func.count(models.DeliveryLog.id)).join(
        models.Subscription, models.Subscription.plan_id == models.MealPlan.id
    ).join(models.DeliveryLog, models.DeliveryLog.subscription_id == models.Subscription.id).filter(
        models.MealPlan.kitchen_id == kitchen_id,
        models.DeliveryLog.delivery_date == target,
        models.DeliveryLog.status == models.DeliveryStatus.SCHEDULED,
    ).group_by(models.MealPlan.diet_type).all()
    prep = {d.value: c for d, c in rows}
    return {"kitchen_id": kitchen_id, "date": target, "total_scheduled": sum(prep.values()), "prep": prep, "display": f"Today's Prep: {prep.get('VEG',0)} Veg, {prep.get('JAIN',0)} Jain, {prep.get('NON_VEG',0)} Non-Veg"}