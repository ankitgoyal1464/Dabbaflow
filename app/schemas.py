from pydantic import BaseModel, Field, field_validator
from datetime import date
from decimal import Decimal
from typing import Optional
import re
from .models import DietType, MealSlot, SubStatus, Role

class UserCreate(BaseModel):
    name: str
    phone: str
    pincode: str = Field(pattern=r"^\d{6}$")
    role: Role = Role.CUSTOMER
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str):
        v = v.replace(" ", "")
        if not re.match(r"^(\+91)?[6-9]\d{9}$", v):
            raise ValueError("Invalid Indian mobile number, must be +91 + 10 digit starting 6-9")
        if not v.startswith("+91"):
            v = "+91" + v[-10:]
        return v

class UserOut(UserCreate):
    id: int
    is_active:bool
    class Config: from_attributes = True

class PlanCreate(BaseModel):
    kitchen_id: int
    title: str
    diet_type: DietType
    price: Decimal = Field(gt=0)
    pincode: str = Field(pattern=r"^\d{6}$")
    is_active: bool = True


class PlanOut(PlanCreate):
    id: int
    class Config: from_attributes = True

class SubscriptionCreate(BaseModel):
    user_id: int
    plan_id: int
    start_date: date
    end_date: date
    meal_slot: MealSlot = MealSlot.LUNCH
    @field_validator("end_date")
    @classmethod
    def check_dates(cls, v, info):
        if info.data.get("start_date") and v < info.data["start_date"]:
            raise ValueError("end_date must be after start_date")
        return v

class SubscriptionOut(SubscriptionCreate):
    id: int
    status: SubStatus
    class Config: from_attributes = True

class PauseCreate(BaseModel):
    start_date: date
    end_date: date
    reason: Optional[str] = None

class GenerateDailyIn(BaseModel):
    delivery_date: Optional[date] = None

class KitchenSummaryOut(BaseModel):
    kitchen_id: int
    date: date
    total_scheduled: int
    prep: dict

class MenuCreate(BaseModel):
    kitchen_id: int
    date: date
    veg_menu: str
    jain_menu: str | None = None
    special_menu: str | None = None
    price: int = 80

class MenuOut(MenuCreate):
    id: int
    class Config:
        from_attributes = True

class PaymentCreate(BaseModel):
    user_id: int
    subscription_id: int
    amount: int
    method: str = "UPI"

class PaymentOut(PaymentCreate):
    id: int
    status: str = "PENDING"
    transaction_id: str | None = None
    class Config:
        from_attributes = True

class DeliveryStatusOut(BaseModel):
    id: int
    delivery_id: int | None = None
    status: str
    class Config:
        from_attributes = True