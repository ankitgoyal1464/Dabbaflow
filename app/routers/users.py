from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/users", tags=["users"])

@router.patch("/{user_id}/deactivate")
def deactivate_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = False
    db.commit()

    # Agar ye Kitchen hai to uske saare Plan bhi band kar do
    if str(user.role) == "Role.KITCHEN" or user.role == "KITCHEN":
        db.query(models.MealPlan).filter(models.MealPlan.kitchen_id == user_id).update({"is_active": False})
        db.commit()

    return {"message": "User deactivated"}

@router.patch("/{user_id}/activate")
def activate_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = True
    db.commit()

    if str(user.role) == "Role.KITCHEN" or user.role == "KITCHEN":
        db.query(models.MealPlan).filter(models.MealPlan.kitchen_id == user_id).update({"is_active": True})
        db.commit()

    return {"message": "User activated"}