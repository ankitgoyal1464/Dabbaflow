from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from ..database import get_db
from .. import models, schemas
from sqlalchemy.dialects.postgresql import insert

router = APIRouter(prefix="/deliveries", tags=["Deliveries"])

@router.post("/generate-daily")
def generate_daily(payload: schemas.GenerateDailyIn, db: Session = Depends(get_db)):
    target = payload.delivery_date or date.today()
    subs = db.query(models.Subscription).filter(
        models.Subscription.status == models.SubStatus.ACTIVE,
        models.Subscription.start_date <= target,
        models.Subscription.end_date >= target,
    ).all()
    created, skipped_paused = 0, 0
    for sub in subs:
        is_paused = db.query(models.SubscriptionPause).filter(
            models.SubscriptionPause.subscription_id == sub.id,
            models.SubscriptionPause.start_date <= target,
            models.SubscriptionPause.end_date >= target,
        ).first()
        if is_paused:
            skipped_paused += 1
            continue
        # Idempotent: ON CONFLICT DO NOTHING
        stmt = insert(models.DeliveryLog).values(
            subscription_id=sub.id, delivery_date=target, meal_slot=sub.meal_slot, status=models.DeliveryStatus.SCHEDULED
        ).on_conflict_do_nothing(index_elements=["subscription_id", "delivery_date", "meal_slot"])
        res = db.execute(stmt.returning(models.DeliveryLog.id))
        if res.fetchone():
            created += 1
    db.commit()
    return {"date": target, "created": created, "skipped_paused": skipped_paused, "message": "Idempotent - dobara chalane pe duplicate nahi banega"}