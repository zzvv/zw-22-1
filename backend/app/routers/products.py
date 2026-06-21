from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Product
from app.schemas.schemas import ProductOut, ProductCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[ProductOut])
def list_products(category: Optional[str] = None, low_stock: Optional[bool] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Product)
    if category: q = q.filter(Product.category == category)
    if low_stock: q = q.filter(Product.stock <= 5)
    return q.order_by(Product.created_at.desc()).all()

@router.post("", response_model=ProductOut)
def create_product(data: ProductCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = Product(**data.dict()); db.add(p); db.commit(); db.refresh(p); return p

@router.put("/{pid}", response_model=ProductOut)
def update_product(pid: int, data: ProductCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = db.query(Product).filter(Product.id == pid).first()
    if not p: raise HTTPException(status_code=404, detail="商品不存在")
    for k, v in data.dict().items(): setattr(p, k, v)
    db.commit(); db.refresh(p); return p

@router.delete("/{pid}")
def delete_product(pid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = db.query(Product).filter(Product.id == pid).first()
    if not p: raise HTTPException(status_code=404, detail="商品不存在")
    db.delete(p); db.commit()
    return {"message": "商品已删除"}
