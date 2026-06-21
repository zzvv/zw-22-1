from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import MemberWallet, WalletTransaction, Customer, SaleOrder, User
from app.schemas.schemas import (
    MemberWalletOut, WalletTransactionOut,
    WalletCreate, WalletRecharge, WalletDeduct, WalletFreeze, WalletReverse
)
from app.routers.auth import get_current_user

router = APIRouter()

WALLET_TX_TYPE_RECHARGE = 'recharge'
WALLET_TX_TYPE_DEDUCT = 'deduct'
WALLET_TX_TYPE_REVERSE = 'reverse'
WALLET_DIRECTION_IN = 'in'
WALLET_DIRECTION_OUT = 'out'

def _get_or_create_wallet(db: Session, customer_id: int) -> MemberWallet:
    wallet = db.query(MemberWallet).filter(MemberWallet.customer_id == customer_id).first()
    if wallet:
        return wallet
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    wallet = MemberWallet(customer_id=customer_id, balance=Decimal("0"))
    db.add(wallet)
    db.commit()
    db.refresh(wallet)
    return wallet

@router.get("", response_model=List[MemberWalletOut])
def list_wallets(
    customer_id: Optional[int] = None,
    is_frozen: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    q = db.query(MemberWallet)
    if customer_id:
        q = q.filter(MemberWallet.customer_id == customer_id)
    if is_frozen is not None:
        q = q.filter(MemberWallet.is_frozen == is_frozen)
    return q.order_by(MemberWallet.created_at.desc()).all()

@router.get("/customer/{customer_id}", response_model=MemberWalletOut)
def get_wallet_by_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wallet = _get_or_create_wallet(db, customer_id)
    return wallet

@router.post("", response_model=MemberWalletOut)
def create_wallet(
    data: WalletCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    existing = db.query(MemberWallet).filter(MemberWallet.customer_id == data.customer_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="该客户已存在钱包账户")
    if data.initial_balance < 0:
        raise HTTPException(status_code=400, detail="初始余额不能为负数")
    wallet = MemberWallet(
        customer_id=data.customer_id,
        balance=data.initial_balance
    )
    db.add(wallet)
    db.flush()
    if data.initial_balance > 0:
        tx = WalletTransaction(
            wallet_id=wallet.id,
            customer_id=data.customer_id,
            type=WALLET_TX_TYPE_RECHARGE,
            amount=data.initial_balance,
            direction=WALLET_DIRECTION_IN,
            balance_after=data.initial_balance,
            operator_id=current_user.id,
            remark="开户初始余额"
        )
        db.add(tx)
    db.commit()
    db.refresh(wallet)
    return wallet

@router.post("/recharge/{customer_id}", response_model=WalletTransactionOut)
def recharge_wallet(
    customer_id: int,
    data: WalletRecharge,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if data.amount <= 0:
        raise HTTPException(status_code=400, detail="充值金额必须大于0")
    wallet = _get_or_create_wallet(db, customer_id)
    if wallet.is_frozen:
        raise HTTPException(status_code=400, detail="钱包已冻结，无法充值")
    new_balance = wallet.balance + data.amount
    wallet.balance = new_balance
    tx = WalletTransaction(
        wallet_id=wallet.id,
        customer_id=customer_id,
        type=WALLET_TX_TYPE_RECHARGE,
        amount=data.amount,
        direction=WALLET_DIRECTION_IN,
        balance_after=new_balance,
        operator_id=current_user.id,
        remark=data.remark or "会员充值"
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx

@router.post("/deduct", response_model=WalletTransactionOut)
def deduct_wallet(
    data: WalletDeduct,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(SaleOrder).filter(SaleOrder.id == data.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    wallet = db.query(MemberWallet).filter(MemberWallet.customer_id == order.customer_id).first()
    if not wallet:
        raise HTTPException(status_code=400, detail="该客户无钱包账户，请先开立")
    if wallet.is_frozen:
        raise HTTPException(status_code=400, detail="钱包已冻结，无法扣款")
    remaining = order.total_amount - order.paid_amount
    if remaining <= 0:
        raise HTTPException(status_code=400, detail="该订单已全额支付，无需扣款")
    deduct_amount = data.amount if data.amount is not None else remaining
    if deduct_amount <= 0:
        raise HTTPException(status_code=400, detail="扣款金额必须大于0")
    if deduct_amount > remaining:
        raise HTTPException(status_code=400, detail=f"扣款金额超过订单未付金额({remaining})")
    if deduct_amount > wallet.balance:
        raise HTTPException(status_code=400, detail=f"钱包余额不足，当前余额：{wallet.balance}")
    existing_deduct = db.query(WalletTransaction).filter(
        WalletTransaction.related_order_id == order.id,
        WalletTransaction.type == WALLET_TX_TYPE_DEDUCT,
        WalletTransaction.is_reversed == False
    ).first()
    if existing_deduct:
        raise HTTPException(status_code=400, detail="该订单已使用钱包扣款，请勿重复操作")
    new_balance = wallet.balance - deduct_amount
    wallet.balance = new_balance
    tx = WalletTransaction(
        wallet_id=wallet.id,
        customer_id=order.customer_id,
        type=WALLET_TX_TYPE_DEDUCT,
        amount=deduct_amount,
        direction=WALLET_DIRECTION_OUT,
        balance_after=new_balance,
        related_order_id=order.id,
        operator_id=current_user.id,
        remark=data.remark or f"订单#{order.id}扣款"
    )
    db.add(tx)
    order.paid_amount = order.paid_amount + deduct_amount
    if order.paid_amount >= order.total_amount:
        order.status = 'paid'
    db.commit()
    db.refresh(tx)
    return tx

@router.put("/freeze/{customer_id}", response_model=MemberWalletOut)
def freeze_wallet(
    customer_id: int,
    data: WalletFreeze,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wallet = _get_or_create_wallet(db, customer_id)
    wallet.is_frozen = data.is_frozen
    db.commit()
    db.refresh(wallet)
    return wallet

@router.post("/reverse", response_model=WalletTransactionOut)
def reverse_transaction(
    data: WalletReverse,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    original_tx = db.query(WalletTransaction).filter(WalletTransaction.id == data.transaction_id).first()
    if not original_tx:
        raise HTTPException(status_code=404, detail="流水不存在")
    if original_tx.is_reversed:
        raise HTTPException(status_code=400, detail="该流水已被冲正，不可重复冲正")
    if original_tx.type == WALLET_TX_TYPE_REVERSE:
        raise HTTPException(status_code=400, detail="冲正流水本身不可被冲正")
    wallet = db.query(MemberWallet).filter(MemberWallet.id == original_tx.wallet_id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="钱包账户不存在")
    if wallet.is_frozen:
        raise HTTPException(status_code=400, detail="钱包已冻结，无法冲正")
    reverse_amount = original_tx.amount
    if original_tx.direction == WALLET_DIRECTION_IN:
        if reverse_amount > wallet.balance:
            raise HTTPException(status_code=400, detail=f"钱包余额不足以冲正，当前余额：{wallet.balance}")
        new_balance = wallet.balance - reverse_amount
        reverse_direction = WALLET_DIRECTION_OUT
    else:
        new_balance = wallet.balance + reverse_amount
        reverse_direction = WALLET_DIRECTION_IN
    wallet.balance = new_balance
    reverse_tx = WalletTransaction(
        wallet_id=wallet.id,
        customer_id=original_tx.customer_id,
        type=WALLET_TX_TYPE_REVERSE,
        amount=reverse_amount,
        direction=reverse_direction,
        balance_after=new_balance,
        related_order_id=original_tx.related_order_id,
        related_transaction_id=original_tx.id,
        operator_id=current_user.id,
        remark=data.remark or f"冲正流水#{original_tx.id}"
    )
    db.add(reverse_tx)
    db.flush()
    original_tx.is_reversed = True
    original_tx.reversed_by_id = reverse_tx.id
    if original_tx.related_order_id and original_tx.type == WALLET_TX_TYPE_DEDUCT:
        order = db.query(SaleOrder).filter(SaleOrder.id == original_tx.related_order_id).first()
        if order:
            order.paid_amount = max(Decimal("0"), order.paid_amount - original_tx.amount)
            if order.paid_amount < order.total_amount:
                order.status = 'unpaid'
    db.commit()
    db.refresh(reverse_tx)
    return reverse_tx

@router.get("/transactions", response_model=List[WalletTransactionOut])
def list_transactions(
    customer_id: Optional[int] = None,
    type: Optional[str] = None,
    order_id: Optional[int] = None,
    is_reversed: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    q = db.query(WalletTransaction)
    if customer_id:
        q = q.filter(WalletTransaction.customer_id == customer_id)
    if type:
        q = q.filter(WalletTransaction.type == type)
    if order_id:
        q = q.filter(WalletTransaction.related_order_id == order_id)
    if is_reversed is not None:
        q = q.filter(WalletTransaction.is_reversed == is_reversed)
    return q.order_by(WalletTransaction.created_at.desc()).all()

@router.get("/transactions/{tx_id}", response_model=WalletTransactionOut)
def get_transaction(
    tx_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tx = db.query(WalletTransaction).filter(WalletTransaction.id == tx_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="流水不存在")
    return tx
