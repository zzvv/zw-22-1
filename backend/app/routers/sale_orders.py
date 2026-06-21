from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import SaleOrder, SaleItem, Product, Customer
from app.schemas.schemas import SaleOrderOut, SaleOrderCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[SaleOrderOut])
def list_orders(status: Optional[str] = None, customer_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(SaleOrder)
    if status: q = q.filter(SaleOrder.status == status)
    if customer_id: q = q.filter(SaleOrder.customer_id == customer_id)
    return q.order_by(SaleOrder.created_at.desc()).all()

@router.post("", response_model=SaleOrderOut)
def create_order(data: SaleOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
    if not customer: raise HTTPException(status_code=404, detail="客户不存在")
    total = Decimal("0")
    items = []
    for item in data.items:
        p = db.query(Product).filter(Product.id == item.product_id).first()
        if not p: raise HTTPException(status_code=404, detail=f"商品 {item.product_id} 不存在")
        if p.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"商品 {p.name} 库存不足")
        total += Decimal(str(item.unit_price)) * item.quantity
        p.stock -= item.quantity
        items.append(SaleItem(product_id=item.product_id, quantity=item.quantity, unit_price=item.unit_price))
    order = SaleOrder(customer_id=data.customer_id, total_amount=total, paid_amount=data.paid_amount, remark=data.remark, status='paid' if data.paid_amount >= total else 'unpaid', items=items)
    db.add(order); db.commit(); db.refresh(order); return order

@router.put("/{oid}/pay")
def pay_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(SaleOrder).filter(SaleOrder.id == oid).first()
    if not order: raise HTTPException(status_code=404, detail="订单不存在")
    order.paid_amount = order.total_amount
    order.status = 'paid'
    db.commit(); return {"message": "订单已支付"}

@router.delete("/{oid}")
def delete_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(SaleOrder).filter(SaleOrder.id == oid).first()
    if not order: raise HTTPException(status_code=404, detail="订单不存在")
    for item in order.items:
        if item.product:
            item.product.stock += item.quantity
    db.delete(order); db.commit()
    return {"message": "订单已删除"}
