import random
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import User, Role

client = TestClient(app)

def setup_data(phone_suffix):
    # har baar naya phone, warna unique wala error aayega
    n = random.randint(100000, 999999)
    db = SessionLocal()

    kitchen = User(name="Test Kitchen", phone=f"90{n}",
                   pincode="302001", role=Role.KITCHEN)
    customer = User(name="Test Customer", phone=f"80{n}",
                    pincode="302001", role=Role.CUSTOMER)
    db.add_all([kitchen, customer])
    db.commit()
    db.refresh(kitchen)
    db.refresh(customer)
    kitchen_id, customer_id = kitchen.id, customer.id
    db.close()

    plan = client.post("/plans/", json={
        "kitchen_id": kitchen_id, "title": "Veg Thali",
        "diet_type": "VEG", "price": 199, "pincode": "302001"
    }).json()
    print("PLAN:", plan)

    return {"id": kitchen_id}, {"id": customer_id}, plan


# TEST 1: Subscription banni chahiye
def test_create_subscription_success():
    kitchen, customer, plan = setup_data("01")
    r = client.post("/subscriptions/", json={
        "user_id": customer["id"], "plan_id": plan["id"],
        "meal_slot": "LUNCH",
        "start_date": "2026-12-26", "end_date": "2026-12-31"
    })
    assert r.status_code in (200, 201)
    assert r.json()["status"] == "ACTIVE"

# TEST 2: Overlapping subscription block honi chahiye
def test_overlapping_subscription_blocked():
    kitchen, customer, plan = setup_data("02")
    data = {
        "user_id": customer["id"], "plan_id": plan["id"],
        "meal_slot": "LUNCH",
        "start_date": "2026-12-26", "end_date": "2026-12-31"
    }
    client.post("/subscriptions/", json=data)
    r = client.post("/subscriptions/", json=data)  # dobara wahi
    assert r.status_code == 400

# TEST 3: Generate-daily dobara chalane pe duplicate nahi banna chahiye
def test_generate_daily_idempotent():
    kitchen, customer, plan = setup_data("03")
    client.post("/subscriptions/", json={
        "user_id": customer["id"], "plan_id": plan["id"],
        "meal_slot": "LUNCH",
        "start_date": "2026-12-26", "end_date": "2026-12-31"
    })
    r1 = client.post("/deliveries/generate-daily", json={"delivery_date":"2026-12-27"})
    r2 = client.post("/deliveries/generate-daily", json={"delivery_date":"2026-12-27"})
    print("first:",r1.status_code,r1.text)
    print("second:",r2.status_code,r2.text)
    assert r2.json()["created"] == 0

# TEST 4: Galat diet_type reject hona chahiye
def test_invalid_diet_type():
    kitchen, customer, plan = setup_data("04")
    r = client.post("/plans/", json={
        "kitchen_id": kitchen["id"], "title": "Galat Plan",
        "diet_type": "veggie", "price": 199
    })
    assert r.status_code == 422

# TEST 5: Jo delivery hai hi nahi, uspe 404 aana chahiye, 500 nahi
def test_delivery_not_found():
    r = client.put("/delivery-status/9999?status=DELIVERED")
    assert r.status_code == 404