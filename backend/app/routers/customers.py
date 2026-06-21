from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Customer, WalletTransaction, MemberWallet
from app.schemas.schemas import CustomerOut, CustomerCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[CustomerOut])
def list_customers(q: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    query = db.query(Customer)
    if q:
        query = query.filter(Customer.name.contains(q) | Customer.phone.contains(q))
    return query.order_by(Customer.created_at.desc()).all()

@router.post("", response_model=CustomerOut)
def create_customer(data: CustomerCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = Customer(**data.dict()); db.add(c); db.commit(); db.refresh(c); return c

@router.put("/{cid}", response_model=CustomerOut)
def update_customer(cid: int, data: CustomerCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(Customer).filter(Customer.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="客户不存在")
    for k, v in data.dict().items(): setattr(c, k, v)
    db.commit(); db.refresh(c); return c

@router.delete("/{cid}")
def delete_customer(cid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(Customer).filter(Customer.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="客户不存在")
    tx_count = db.query(WalletTransaction).filter(WalletTransaction.customer_id == cid).count()
    if tx_count > 0:
        raise HTTPException(status_code=400, detail=f"该客户存在{tx_count}条钱包流水记录，不可删除。如需调整请使用流水冲正功能。")
    wallet = db.query(MemberWallet).filter(MemberWallet.customer_id == cid).first()
    if wallet:
        db.delete(wallet)
    db.delete(c); db.commit()
    return {"message": "客户已删除"}
