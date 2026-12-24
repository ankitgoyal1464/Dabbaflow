from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Payment
from app.schemas import PaymentCreate, PaymentOut

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/create-order", response_model=PaymentOut)
def create_order(payload: PaymentCreate, db: Session = Depends(get_db)):
    row = Payment(**payload.dict(), status="PENDING")
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@router.post("/{payment_id}/verify", response_model=PaymentOut)
def verify_payment(payment_id: int, transaction_id: str, db: Session = Depends(get_db)):
    row = db.query(Payment).filter(Payment.id == payment_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="payment not found")
    row.status = "SUCCESS"
    row.transaction_id = transaction_id
    db.commit()
    db.refresh(row)
    return row

@router.get("/history/{user_id}", response_model=list[PaymentOut])
def history(user_id: int, db: Session = Depends(get_db)):
    return db.query(Payment).filter(Payment.user_id == user_id).all()