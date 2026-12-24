from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import DeliveryLog
from app.schemas import DeliveryStatusOut

router = APIRouter(prefix="/delivery-status", tags=["Delivery Status"])

@router.get("/{delivery_id}", response_model=DeliveryStatusOut)
def get_status(delivery_id: int, db: Session = Depends(get_db)):
    row = db.query(DeliveryLog).filter(DeliveryLog.id == delivery_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return row

@router.put("/{delivery_id}")
def update_status(delivery_id: int, status: str, db: Session = Depends(get_db)):
    row = db.query(DeliveryLog).filter(DeliveryLog.id == delivery_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Delivery not found")
    row.status = status
    db.commit()
    db.refresh(row)
    return row