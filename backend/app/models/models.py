from sqlalchemy import Column, Integer, String, DateTime, Date, Numeric, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    role = Column(String(20), default='staff')
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class Customer(Base):
    __tablename__ = 'customers'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    phone = Column(String(20))
    address = Column(String(255))
    email = Column(String(100))
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    pets = relationship('Pet', back_populates='owner', cascade='all, delete-orphan')
    wallet = relationship('MemberWallet', back_populates='customer', uselist=False, cascade='all, delete-orphan')

class Pet(Base):
    __tablename__ = 'pets'
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey('customers.id'))
    name = Column(String(50), nullable=False)
    breed = Column(String(50))
    species = Column(String(20), default='dog')
    gender = Column(String(10))
    birthday = Column(Date)
    weight = Column(Numeric(5, 2))
    color = Column(String(30))
    character_note = Column(Text)
    diet_note = Column(Text)
    medical_note = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    owner = relationship('Customer', back_populates='pets')
    records = relationship('HealthRecord', back_populates='pet', cascade='all, delete-orphan')
    boardings = relationship('Boarding', back_populates='pet')
    training_orders = relationship('TrainingOrder', back_populates='pet')

class HealthRecord(Base):
    __tablename__ = 'health_records'
    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey('pets.id'))
    record_type = Column(String(20), nullable=False)
    record_date = Column(Date, nullable=False)
    next_date = Column(Date)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    pet = relationship('Pet', back_populates='records')

class Kennel(Base):
    __tablename__ = 'kennels'
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), nullable=False, unique=True)
    size = Column(String(20), default='medium')
    status = Column(String(20), default='available')
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    boardings = relationship('Boarding', back_populates='kennel')

class Staff(Base):
    __tablename__ = 'staff'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    phone = Column(String(20))
    role = Column(String(20), default='caretaker')
    hire_date = Column(Date)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    sessions = relationship('TrainingSession', back_populates='trainer')

class Boarding(Base):
    __tablename__ = 'boardings'
    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey('pets.id'))
    kennel_id = Column(Integer, ForeignKey('kennels.id'))
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime)
    daily_fee = Column(Numeric(10, 2), default=0)
    status = Column(String(20), default='checked_in')
    total_fee = Column(Numeric(10, 2), default=0)
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    pet = relationship('Pet')
    kennel = relationship('Kennel', back_populates='boardings')
    daily_cares = relationship('DailyCare', back_populates='boarding', cascade='all, delete-orphan')

class DailyCare(Base):
    __tablename__ = 'daily_cares'
    id = Column(Integer, primary_key=True, index=True)
    boarding_id = Column(Integer, ForeignKey('boardings.id'))
    care_date = Column(Date, nullable=False)
    food_status = Column(String(20))
    poop_status = Column(String(20))
    mood = Column(String(20))
    photo_url = Column(String(255))
    note = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    boarding = relationship('Boarding', back_populates='daily_cares')

class TrainingCourse(Base):
    __tablename__ = 'training_courses'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    category = Column(String(50))
    duration_minutes = Column(Integer, default=45)
    session_count = Column(Integer, default=1)
    price = Column(Numeric(10, 2), default=0)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    orders = relationship('TrainingOrder', back_populates='course')

class TrainingOrder(Base):
    __tablename__ = 'training_orders'
    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey('pets.id'))
    course_id = Column(Integer, ForeignKey('training_courses.id'))
    trainer_id = Column(Integer, ForeignKey('staff.id'))
    total_sessions = Column(Integer, default=0)
    used_sessions = Column(Integer, default=0)
    amount = Column(Numeric(10, 2), default=0)
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.now)
    pet = relationship('Pet', back_populates='training_orders')
    course = relationship('TrainingCourse', back_populates='orders')
    trainer = relationship('Staff')
    sessions = relationship('TrainingSession', back_populates='order', cascade='all, delete-orphan')

class TrainingSession(Base):
    __tablename__ = 'training_sessions'
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey('training_orders.id'))
    trainer_id = Column(Integer, ForeignKey('staff.id'))
    session_date = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, default=45)
    content = Column(Text)
    effect = Column(Text)
    status = Column(String(20), default='scheduled')
    created_at = Column(DateTime, default=datetime.now)
    order = relationship('TrainingOrder', back_populates='sessions')
    trainer = relationship('Staff', back_populates='sessions')

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    category = Column(String(50))
    price = Column(Numeric(10, 2), default=0)
    stock = Column(Integer, default=0)
    unit = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    items = relationship('SaleItem', back_populates='product')

class SaleOrder(Base):
    __tablename__ = 'sale_orders'
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey('customers.id'))
    total_amount = Column(Numeric(10, 2), default=0)
    paid_amount = Column(Numeric(10, 2), default=0)
    status = Column(String(20), default='unpaid')
    remark = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    customer = relationship('Customer')
    items = relationship('SaleItem', back_populates='order', cascade='all, delete-orphan')

class SaleItem(Base):
    __tablename__ = 'sale_items'
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey('sale_orders.id'))
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer, default=1)
    unit_price = Column(Numeric(10, 2), default=0)
    product = relationship('Product', back_populates='items')
    order = relationship('SaleOrder', back_populates='items')

class MemberWallet(Base):
    __tablename__ = 'member_wallets'
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), unique=True, nullable=False)
    balance = Column(Numeric(12, 2), default=0)
    is_frozen = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    customer = relationship('Customer', back_populates='wallet')
    transactions = relationship('WalletTransaction', back_populates='wallet', cascade='all, delete-orphan')

class WalletTransaction(Base):
    __tablename__ = 'wallet_transactions'
    id = Column(Integer, primary_key=True, index=True)
    wallet_id = Column(Integer, ForeignKey('member_wallets.id'), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)
    type = Column(String(20), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    direction = Column(String(10), nullable=False)
    balance_after = Column(Numeric(12, 2), nullable=False)
    related_order_id = Column(Integer, ForeignKey('sale_orders.id'))
    related_transaction_id = Column(Integer, ForeignKey('wallet_transactions.id'))
    operator_id = Column(Integer, ForeignKey('users.id'))
    remark = Column(Text)
    is_reversed = Column(Boolean, default=False)
    reversed_by_id = Column(Integer, ForeignKey('wallet_transactions.id'))
    created_at = Column(DateTime, default=datetime.now)
    wallet = relationship('MemberWallet', back_populates='transactions')
    related_transaction = relationship('WalletTransaction', remote_side=[id], foreign_keys=[related_transaction_id])
    reversed_by = relationship('WalletTransaction', remote_side=[id], foreign_keys=[reversed_by_id])
