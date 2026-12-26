import enum
from sqlalchemy import Column, Integer, String, Numeric, Boolean, Date, DateTime, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Role(str, enum.Enum):
    CUSTOMER = "CUSTOMER"
    KITCHEN = "KITCHEN"

class DietType(str, enum.Enum):
    VEG = "VEG"
    NON_VEG = "NON_VEG"
    JAIN = "JAIN"

class MealSlot(str, enum.Enum):
    LUNCH = "LUNCH"
    DINNER = "DINNER"

class SubStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    EXPIRED = "EXPIRED"

class DeliveryStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    SKIPPED = "SKIPPED"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15), nullable=False, unique=True, index=True)
    pincode = Column(String(6), nullable=False, index=True)
    role = Column(Enum(Role), nullable=False, default=Role.CUSTOMER)
    is_active = Column(Boolean, default=True,nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    plans = relationship("MealPlan", back_populates="kitchen")
    subscriptions = relationship("Subscription", back_populates="user")

class MealPlan(Base):
    __tablename__ = "meal_plans"
    id = Column(Integer, primary_key=True)
    kitchen_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    diet_type = Column(Enum(DietType), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    pincode = Column(String(6), nullable=False, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    kitchen = relationship("User", back_populates="plans")
    subscriptions = relationship("Subscription", back_populates="plan")

class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("meal_plans.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    meal_slot = Column(Enum(MealSlot), nullable=False, default=MealSlot.LUNCH)
    status = Column(Enum(SubStatus), nullable=False, default=SubStatus.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    user = relationship("User", back_populates="subscriptions")
    plan = relationship("MealPlan", back_populates="subscriptions")
    pauses = relationship("SubscriptionPause", back_populates="subscription", cascade="all, delete-orphan")
    deliveries = relationship("DeliveryLog", back_populates="subscription", cascade="all, delete-orphan")

class SubscriptionPause(Base):
    __tablename__ = "subscription_pauses"
    id = Column(Integer, primary_key=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(String(200), nullable=True)
    subscription = relationship("Subscription", back_populates="pauses")

class DeliveryLog(Base):
    __tablename__ = "delivery_logs"
    id = Column(Integer, primary_key=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=False)
    delivery_date = Column(Date, nullable=False, index=True)
    meal_slot = Column(Enum(MealSlot), nullable=False)
    status = Column(Enum(DeliveryStatus), nullable=False, default=DeliveryStatus.SCHEDULED)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    subscription = relationship("Subscription", back_populates="deliveries")
    __table_args__ = (UniqueConstraint("subscription_id", "delivery_date", "meal_slot", name="uq_delivery_once"),)

class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, index=True)
    kitchen_id = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)
    veg_menu = Column(String, nullable=False)
    nonveg_menu = Column(String,nullable=True)
    jain_menu = Column(String, nullable=True)
    special_menu = Column(String, nullable=True)
    price = Column(Integer, default=80)
    
class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    subscription_id = Column(Integer, nullable=False)
    amount = Column(Integer, nullable=False)
    method = Column(String, default="UPI")  # UPI, CARD, CASH
    status = Column(String, default="PENDING")  # PENDING, SUCCESS, FAILED
    transaction_id = Column(String, nullable=True)