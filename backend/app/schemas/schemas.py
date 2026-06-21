from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    role: str = "staff"

class CustomerOut(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    email: Optional[str] = None
    remark: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class CustomerCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    email: Optional[str] = None
    remark: Optional[str] = None

class PetOut(BaseModel):
    id: int
    owner_id: int
    name: str
    breed: Optional[str] = None
    species: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    weight: Optional[Decimal] = None
    color: Optional[str] = None
    character_note: Optional[str] = None
    diet_note: Optional[str] = None
    medical_note: Optional[str] = None
    created_at: datetime
    owner: Optional[CustomerOut] = None
    class Config:
        from_attributes = True

class PetCreate(BaseModel):
    owner_id: int
    name: str
    breed: Optional[str] = None
    species: Optional[str] = "dog"
    gender: Optional[str] = None
    birthday: Optional[date] = None
    weight: Optional[Decimal] = None
    color: Optional[str] = None
    character_note: Optional[str] = None
    diet_note: Optional[str] = None
    medical_note: Optional[str] = None

class HealthRecordOut(BaseModel):
    id: int
    pet_id: int
    record_type: str
    record_date: date
    next_date: Optional[date] = None
    description: Optional[str] = None
    created_at: datetime
    pet: Optional[PetOut] = None
    class Config:
        from_attributes = True

class HealthRecordCreate(BaseModel):
    pet_id: int
    record_type: str
    record_date: date
    next_date: Optional[date] = None
    description: Optional[str] = None

class KennelOut(BaseModel):
    id: int
    code: str
    size: Optional[str] = None
    status: str
    remark: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class KennelCreate(BaseModel):
    code: str
    size: Optional[str] = "medium"
    remark: Optional[str] = None

class StaffOut(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    role: Optional[str] = None
    hire_date: Optional[date] = None
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class StaffCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    role: Optional[str] = "caretaker"
    hire_date: Optional[date] = None

class BoardingOut(BaseModel):
    id: int
    pet_id: int
    kennel_id: int
    check_in: datetime
    check_out: Optional[datetime] = None
    daily_fee: Decimal
    status: str
    total_fee: Optional[Decimal] = None
    remark: Optional[str] = None
    created_at: datetime
    pet: Optional[PetOut] = None
    kennel: Optional[KennelOut] = None
    class Config:
        from_attributes = True

class BoardingCreate(BaseModel):
    pet_id: int
    kennel_id: int
    check_in: datetime
    check_out: Optional[datetime] = None
    daily_fee: Decimal = Decimal("0")
    remark: Optional[str] = None

class DailyCareOut(BaseModel):
    id: int
    boarding_id: int
    care_date: date
    food_status: Optional[str] = None
    poop_status: Optional[str] = None
    mood: Optional[str] = None
    photo_url: Optional[str] = None
    note: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class DailyCareCreate(BaseModel):
    boarding_id: int
    care_date: date
    food_status: Optional[str] = None
    poop_status: Optional[str] = None
    mood: Optional[str] = None
    photo_url: Optional[str] = None
    note: Optional[str] = None

class TrainingCourseOut(BaseModel):
    id: int
    name: str
    category: Optional[str] = None
    duration_minutes: int
    session_count: int
    price: Decimal
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class TrainingCourseCreate(BaseModel):
    name: str
    category: Optional[str] = None
    duration_minutes: int = 45
    session_count: int = 1
    price: Decimal = Decimal("0")
    description: Optional[str] = None

class TrainingOrderOut(BaseModel):
    id: int
    pet_id: int
    course_id: int
    trainer_id: int
    total_sessions: int
    used_sessions: int
    amount: Decimal
    status: str
    created_at: datetime
    pet: Optional[PetOut] = None
    course: Optional[TrainingCourseOut] = None
    trainer: Optional[StaffOut] = None
    class Config:
        from_attributes = True

class TrainingOrderCreate(BaseModel):
    pet_id: int
    course_id: int
    trainer_id: int
    total_sessions: int = 1
    amount: Decimal = Decimal("0")

class TrainingSessionOut(BaseModel):
    id: int
    order_id: int
    trainer_id: int
    session_date: datetime
    duration_minutes: int
    content: Optional[str] = None
    effect: Optional[str] = None
    status: str
    created_at: datetime
    order: Optional[TrainingOrderOut] = None
    trainer: Optional[StaffOut] = None
    class Config:
        from_attributes = True

class TrainingSessionCreate(BaseModel):
    order_id: int
    trainer_id: int
    session_date: datetime
    duration_minutes: int = 45
    content: Optional[str] = None
    effect: Optional[str] = None
    status: str = "scheduled"

class ProductOut(BaseModel):
    id: int
    name: str
    category: Optional[str] = None
    price: Decimal
    stock: int
    unit: Optional[str] = None
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    name: str
    category: Optional[str] = None
    price: Decimal = Decimal("0")
    stock: int = 0
    unit: Optional[str] = None

class SaleItemOut(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    product: Optional[ProductOut] = None
    class Config:
        from_attributes = True

class SaleOrderOut(BaseModel):
    id: int
    customer_id: int
    total_amount: Decimal
    paid_amount: Decimal
    status: str
    remark: Optional[str] = None
    created_at: datetime
    customer: Optional[CustomerOut] = None
    items: List[SaleItemOut] = []
    class Config:
        from_attributes = True

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: int = 1
    unit_price: Decimal = Decimal("0")

class SaleOrderCreate(BaseModel):
    customer_id: int
    items: List[SaleItemCreate]
    paid_amount: Decimal = Decimal("0")
    remark: Optional[str] = None

class DashboardStats(BaseModel):
    total_customers: int
    total_pets: int
    boarding_today: int
    active_trainings: int
    pending_reminders: int
    today_revenue: Decimal

class RecentBoarding(BaseModel):
    pet_name: str
    owner_name: str
    kennel_code: str
    status: str

class DashboardOut(BaseModel):
    stats: DashboardStats
    recent_boardings: List[BoardingOut]
    upcoming_sessions: List[TrainingSessionOut]
    low_stock_products: List[ProductOut]

class MemberWalletOut(BaseModel):
    id: int
    customer_id: int
    balance: Decimal
    is_frozen: bool
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerOut] = None
    class Config:
        from_attributes = True

class WalletTransactionOut(BaseModel):
    id: int
    wallet_id: int
    customer_id: int
    type: str
    amount: Decimal
    direction: str
    balance_after: Decimal
    related_order_id: Optional[int] = None
    related_transaction_id: Optional[int] = None
    operator_id: Optional[int] = None
    remark: Optional[str] = None
    is_reversed: bool
    reversed_by_id: Optional[int] = None
    created_at: datetime
    customer: Optional[CustomerOut] = None
    class Config:
        from_attributes = True

class WalletCreate(BaseModel):
    customer_id: int
    initial_balance: Decimal = Decimal("0")

class WalletRecharge(BaseModel):
    amount: Decimal
    remark: Optional[str] = None

class WalletDeduct(BaseModel):
    order_id: int
    amount: Optional[Decimal] = None
    remark: Optional[str] = None

class WalletFreeze(BaseModel):
    is_frozen: bool
    remark: Optional[str] = None

class WalletReverse(BaseModel):
    transaction_id: int
    remark: Optional[str] = None
