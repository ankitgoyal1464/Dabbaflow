from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from app.database import get_db
from app.models import Menu
from app.schemas import MenuCreate, MenuOut

router = APIRouter(prefix="/menu", tags=["Menu"])

@router.post("/", response_model=MenuOut)
def create_menu(menu: MenuCreate, db: Session = Depends(get_db)):
    new_menu = Menu(**menu.dict())
    db.add(new_menu)
    db.commit()
    db.refresh(new_menu)
    return new_menu

@router.get("/today", response_model=list[MenuOut])
def get_today_menu(kitchen_id: int, db: Session = Depends(get_db)):
    return db.query(Menu).filter(Menu.kitchen_id == kitchen_id, Menu.date == date.today()).all()

@router.get("/week", response_model=list[MenuOut])
def get_week_menu(kitchen_id: int, db: Session = Depends(get_db)):
    return db.query(Menu).filter(Menu.kitchen_id == kitchen_id).order_by(Menu.date).limit(7).all()