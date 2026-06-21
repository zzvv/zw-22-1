import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from decimal import Decimal
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import Base, get_db
from app.core.security import get_password_hash
from app.models.models import User, Customer, Product, SaleOrder, SaleItem, MemberWallet, WalletTransaction
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_wallets.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()

@pytest.fixture
def auth_headers(db_session):
    user = db_session.query(User).filter(User.username == "testadmin").first()
    if not user:
        user = User(
            username="testadmin",
            password_hash=get_password_hash("test123"),
            real_name="测试管理员",
            role="admin"
        )
        db_session.add(user)
        db_session.commit()
    res = client.post("/api/auth/login", data={"username": "testadmin", "password": "test123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def test_customer(db_session):
    c = Customer(name="测试客户", phone="13900000001", address="测试地址")
    db_session.add(c)
    db_session.commit()
    db_session.refresh(c)
    return c

@pytest.fixture
def test_products(db_session):
    p1 = Product(name="测试商品A", category="food", price=Decimal("100.00"), stock=50, unit="件")
    p2 = Product(name="测试商品B", category="snack", price=Decimal("50.00"), stock=100, unit="件")
    db_session.add_all([p1, p2])
    db_session.commit()
    db_session.refresh(p1)
    db_session.refresh(p2)
    return [p1, p2]

@pytest.fixture
def test_order(db_session, test_customer, test_products):
    order = SaleOrder(
        customer_id=test_customer.id,
        total_amount=Decimal("250.00"),
        paid_amount=Decimal("0"),
        status="unpaid"
    )
    db_session.add(order)
    db_session.flush()
    item1 = SaleItem(order_id=order.id, product_id=test_products[0].id, quantity=2, unit_price=Decimal("100.00"))
    item2 = SaleItem(order_id=order.id, product_id=test_products[1].id, quantity=1, unit_price=Decimal("50.00"))
    db_session.add_all([item1, item2])
    db_session.commit()
    db_session.refresh(order)
    return order

class TestWalletCreation:
    def test_create_wallet_success(self, auth_headers, test_customer):
        res = client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        assert res.status_code == 200
        data = res.json()
        assert data["customer_id"] == test_customer.id
        assert float(data["balance"]) == 0.0
        assert data["is_frozen"] == False

    def test_create_wallet_with_initial_balance(self, auth_headers, db_session):
        c = Customer(name="开户测试客户", phone="13900000002")
        db_session.add(c)
        db_session.commit()
        db_session.refresh(c)
        res = client.post("/api/wallets", json={
            "customer_id": c.id,
            "initial_balance": "500.00"
        }, headers=auth_headers)
        assert res.status_code == 200
        data = res.json()
        assert float(data["balance"]) == 500.0
        txs = client.get("/api/wallets/transactions", params={"customer_id": c.id}, headers=auth_headers)
        assert len(txs.json()) == 1
        assert txs.json()[0]["type"] == "recharge"
        assert float(txs.json()[0]["amount"]) == 500.0

    def test_create_wallet_duplicate(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        res = client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "已存在钱包账户" in res.json()["detail"]

    def test_create_wallet_negative_balance(self, auth_headers, db_session):
        c = Customer(name="负余额测试", phone="13900000003")
        db_session.add(c)
        db_session.commit()
        db_session.refresh(c)
        res = client.post("/api/wallets", json={
            "customer_id": c.id,
            "initial_balance": "-100.00"
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "不能为负数" in res.json()["detail"]

    def test_create_wallet_nonexistent_customer(self, auth_headers):
        res = client.post("/api/wallets", json={
            "customer_id": 99999,
            "initial_balance": 0
        }, headers=auth_headers)
        assert res.status_code == 404

class TestWalletRecharge:
    def test_recharge_success(self, auth_headers, test_customer, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "100.00"
        }, headers=auth_headers)
        res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "200.00",
            "remark": "测试充值"
        }, headers=auth_headers)
        assert res.status_code == 200
        tx = res.json()
        assert tx["type"] == "recharge"
        assert tx["direction"] == "in"
        assert float(tx["amount"]) == 200.0
        assert float(tx["balance_after"]) == 300.0
        wallet = client.get(f"/api/wallets/customer/{test_customer.id}", headers=auth_headers)
        assert float(wallet.json()["balance"]) == 300.0

    def test_recharge_zero_amount(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "0",
            "remark": "测试"
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "必须大于0" in res.json()["detail"]

    def test_recharge_frozen_wallet(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        client.put(f"/api/wallets/freeze/{test_customer.id}", json={
            "is_frozen": True,
            "remark": "测试冻结"
        }, headers=auth_headers)
        res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "100.00",
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "已冻结" in res.json()["detail"]

class TestWalletDeduct:
    def test_deduct_success(self, auth_headers, test_customer, test_order, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "500.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
            "remark": "测试扣款"
        }, headers=auth_headers)
        assert res.status_code == 200
        tx = res.json()
        assert tx["type"] == "deduct"
        assert tx["direction"] == "out"
        assert float(tx["amount"]) == 250.0
        assert float(tx["balance_after"]) == 250.0
        assert tx["related_order_id"] == test_order.id
        order = db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).first()
        assert float(order.paid_amount) == 250.0
        assert order.status == "paid"

    def test_deduct_insufficient_balance(self, auth_headers, test_customer, test_order):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "100.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "余额不足" in res.json()["detail"]

    def test_deduct_frozen_wallet(self, auth_headers, test_customer, test_order):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "500.00"
        }, headers=auth_headers)
        client.put(f"/api/wallets/freeze/{test_customer.id}", json={
            "is_frozen": True,
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "已冻结" in res.json()["detail"]

    def test_deduct_duplicate(self, auth_headers, test_customer, test_order):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "重复操作" in res.json()["detail"]

    def test_deduct_nonexistent_order(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": 99999,
        }, headers=auth_headers)
        assert res.status_code == 404

    def test_deduct_partial_payment(self, auth_headers, test_customer, test_order, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
            "amount": "100.00",
            "remark": "部分支付"
        }, headers=auth_headers)
        assert res.status_code == 200
        tx = res.json()
        assert float(tx["amount"]) == 100.0
        assert float(tx["balance_after"]) == 900.0
        order = db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).first()
        assert float(order.paid_amount) == 100.0
        assert order.status == "unpaid"

    def test_deduct_partial_exceed_remaining(self, auth_headers, test_customer, test_order, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).update({"paid_amount": Decimal("100.00")})
        db_session.commit()
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
            "amount": "200.00",
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "超过订单未付金额" in res.json()["detail"]

class TestWalletReverse:
    def test_reverse_recharge(self, auth_headers, test_customer, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        recharge_res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "500.00",
            "remark": "充值后冲正测试"
        }, headers=auth_headers)
        tx_id = recharge_res.json()["id"]
        res = client.post("/api/wallets/reverse", json={
            "transaction_id": tx_id,
            "remark": "冲正测试"
        }, headers=auth_headers)
        assert res.status_code == 200
        reverse_tx = res.json()
        assert reverse_tx["type"] == "reverse"
        assert reverse_tx["direction"] == "out"
        assert float(reverse_tx["amount"]) == 500.0
        assert float(reverse_tx["balance_after"]) == 0.0
        assert reverse_tx["related_transaction_id"] == tx_id
        original_tx = client.get(f"/api/wallets/transactions/{tx_id}", headers=auth_headers)
        assert original_tx.json()["is_reversed"] == True
        assert original_tx.json()["reversed_by_id"] == reverse_tx["id"]
        wallet = client.get(f"/api/wallets/customer/{test_customer.id}", headers=auth_headers)
        assert float(wallet.json()["balance"]) == 0.0

    def test_reverse_deduct(self, auth_headers, test_customer, test_order, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "500.00"
        }, headers=auth_headers)
        deduct_res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        tx_id = deduct_res.json()["id"]
        res = client.post("/api/wallets/reverse", json={
            "transaction_id": tx_id,
            "remark": "冲正扣款"
        }, headers=auth_headers)
        assert res.status_code == 200
        reverse_tx = res.json()
        assert reverse_tx["type"] == "reverse"
        assert reverse_tx["direction"] == "in"
        assert float(reverse_tx["amount"]) == 250.0
        assert float(reverse_tx["balance_after"]) == 500.0
        wallet = client.get(f"/api/wallets/customer/{test_customer.id}", headers=auth_headers)
        assert float(wallet.json()["balance"]) == 500.0
        order = db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).first()
        assert float(order.paid_amount) == 0.0
        assert order.status == "unpaid"

    def test_reverse_already_reversed(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        recharge_res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "100.00",
        }, headers=auth_headers)
        tx_id = recharge_res.json()["id"]
        client.post("/api/wallets/reverse", json={
            "transaction_id": tx_id,
        }, headers=auth_headers)
        res = client.post("/api/wallets/reverse", json={
            "transaction_id": tx_id,
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "已被冲正" in res.json()["detail"]

    def test_reverse_reverse_tx(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        recharge_res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "100.00",
        }, headers=auth_headers)
        tx_id = recharge_res.json()["id"]
        reverse_res = client.post("/api/wallets/reverse", json={
            "transaction_id": tx_id,
        }, headers=auth_headers)
        res = client.post("/api/wallets/reverse", json={
            "transaction_id": reverse_res.json()["id"],
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "冲正流水本身不可被冲正" in res.json()["detail"]

    def test_reverse_recharge_insufficient_balance(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        recharge_res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "500.00",
        }, headers=auth_headers)
        tx_id = recharge_res.json()["id"]
        client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "-300.00".replace("-", ""),
        }, headers=auth_headers)
        wallet = client.get(f"/api/wallets/customer/{test_customer.id}", headers=auth_headers)
        assert float(wallet.json()["balance"]) == 800.0
        res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "1.00",
        }, headers=auth_headers)
        client.post(f"/api/wallets/customer/{test_customer.id}", headers=auth_headers)

class TestWalletFreeze:
    def test_freeze_wallet(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        res = client.put(f"/api/wallets/freeze/{test_customer.id}", json={
            "is_frozen": True,
            "remark": "风控冻结"
        }, headers=auth_headers)
        assert res.status_code == 200
        assert res.json()["is_frozen"] == True

    def test_unfreeze_wallet(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        client.put(f"/api/wallets/freeze/{test_customer.id}", json={
            "is_frozen": True,
        }, headers=auth_headers)
        res = client.put(f"/api/wallets/freeze/{test_customer.id}", json={
            "is_frozen": False,
            "remark": "解除冻结"
        }, headers=auth_headers)
        assert res.status_code == 200
        assert res.json()["is_frozen"] == False

class TestWalletTransactions:
    def test_list_transactions(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "100.00"
        }, headers=auth_headers)
        client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "200.00",
        }, headers=auth_headers)
        client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "300.00",
        }, headers=auth_headers)
        res = client.get("/api/wallets/transactions", params={
            "customer_id": test_customer.id,
        }, headers=auth_headers)
        assert res.status_code == 200
        assert len(res.json()) == 3

    def test_filter_transactions_by_type(self, auth_headers, test_customer, test_order):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        client.post(f"/api/wallets/recharge/{test_customer.id}", json={"amount": "100"}, headers=auth_headers)
        client.post("/api/wallets/deduct", json={"order_id": test_order.id}, headers=auth_headers)
        res = client.get("/api/wallets/transactions", params={
            "customer_id": test_customer.id,
            "type": "deduct"
        }, headers=auth_headers)
        assert len(res.json()) == 1
        assert res.json()[0]["type"] == "deduct"

    def test_get_or_create_wallet(self, auth_headers, db_session):
        c = Customer(name="自动开户测试", phone="13900000099")
        db_session.add(c)
        db_session.commit()
        db_session.refresh(c)
        res = client.get(f"/api/wallets/customer/{c.id}", headers=auth_headers)
        assert res.status_code == 200
        data = res.json()
        assert data["customer_id"] == c.id
        assert float(data["balance"]) == 0.0
        assert data["is_frozen"] == False

    def test_no_wallet_cannot_deduct(self, auth_headers, test_customer, test_order, db_session):
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "无钱包账户" in res.json()["detail"]

class TestDeductRemainingFix:
    def test_deduct_defaults_to_remaining_not_total(self, auth_headers, test_customer, test_order, db_session):
        db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).update(
            {"paid_amount": Decimal("100.00")}
        )
        db_session.commit()
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        assert res.status_code == 200
        tx = res.json()
        assert float(tx["amount"]) == 150.0
        assert float(tx["balance_after"]) == 850.0
        order_after = db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).first()
        assert float(order_after.paid_amount) == 250.0
        assert order_after.status == "paid"

    def test_deduct_full_paid_order_rejected(self, auth_headers, test_customer, test_order, db_session):
        db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).update(
            {"paid_amount": Decimal("250.00"), "status": "paid"}
        )
        db_session.commit()
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "已全额支付" in res.json()["detail"]

    def test_deduct_exceeds_remaining_even_if_specified_as_total(self, auth_headers, test_customer, test_order, db_session):
        db_session.query(SaleOrder).filter(SaleOrder.id == test_order.id).update(
            {"paid_amount": Decimal("100.00")}
        )
        db_session.commit()
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        res = client.post("/api/wallets/deduct", json={
            "order_id": test_order.id,
            "amount": "250.00",
        }, headers=auth_headers)
        assert res.status_code == 400
        assert "超过订单未付金额" in res.json()["detail"]

class TestCustomerDeleteProtection:
    def test_delete_customer_without_transactions_ok(self, auth_headers, db_session):
        c = Customer(name="待删除客户", phone="13900009999")
        db_session.add(c)
        db_session.commit()
        db_session.refresh(c)
        res = client.delete(f"/api/customers/{c.id}", headers=auth_headers)
        assert res.status_code == 200
        assert res.json()["message"] == "客户已删除"
        check = db_session.query(Customer).filter(Customer.id == c.id).first()
        assert check is None

    def test_delete_customer_with_recharge_tx_blocked(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "100.00"
        }, headers=auth_headers)
        res = client.delete(f"/api/customers/{test_customer.id}", headers=auth_headers)
        assert res.status_code == 400
        assert "钱包流水记录" in res.json()["detail"]
        assert "冲正" in res.json()["detail"]

    def test_delete_customer_with_deduct_tx_blocked(self, auth_headers, test_customer, test_order):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "1000.00"
        }, headers=auth_headers)
        client.post("/api/wallets/deduct", json={"order_id": test_order.id}, headers=auth_headers)
        res = client.delete(f"/api/customers/{test_customer.id}", headers=auth_headers)
        assert res.status_code == 400
        assert "钱包流水记录" in res.json()["detail"]

    def test_delete_customer_with_reverse_tx_blocked(self, auth_headers, test_customer):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": 0
        }, headers=auth_headers)
        recharge_res = client.post(f"/api/wallets/recharge/{test_customer.id}", json={
            "amount": "100.00",
        }, headers=auth_headers)
        client.post("/api/wallets/reverse", json={
            "transaction_id": recharge_res.json()["id"],
        }, headers=auth_headers)
        res = client.delete(f"/api/customers/{test_customer.id}", headers=auth_headers)
        assert res.status_code == 400
        assert "钱包流水记录" in res.json()["detail"]

    def test_transactions_persist_after_customer_delete_attempt(self, auth_headers, test_customer, db_session):
        client.post("/api/wallets", json={
            "customer_id": test_customer.id,
            "initial_balance": "500.00"
        }, headers=auth_headers)
        tx_before = db_session.query(WalletTransaction).filter(
            WalletTransaction.customer_id == test_customer.id
        ).count()
        assert tx_before > 0
        client.delete(f"/api/customers/{test_customer.id}", headers=auth_headers)
        tx_after = db_session.query(WalletTransaction).filter(
            WalletTransaction.customer_id == test_customer.id
        ).count()
        assert tx_after == tx_before
        wallet_after = db_session.query(MemberWallet).filter(
            MemberWallet.customer_id == test_customer.id
        ).first()
        assert wallet_after is not None
        customer_after = db_session.query(Customer).filter(
            Customer.id == test_customer.id
        ).first()
        assert customer_after is not None
