from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Kennel
from app.schemas.schemas import KennelOut, KennelCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[KennelOut])
def list_kennels(status: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Kennel)
    if status: q = q.filter(Kennel.status == status)
    return q.order_by(Kennel.code.asc()).all()

@router.post("", response_model=KennelOut)
def create_kennel(data: KennelCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if db.query(Kennel).filter(Kennel.code == data.code).first():
        raise HTTPException(status_code=400, detail="笼位编号已存在")
    k = Kennel(**data.dict()); db.add(k); db.commit(); db.refresh(k); return k

@router.put("/{kid}", response_model=KennelOut)
def update_kennel(kid: int, data: KennelCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    k = db.query(Kennel).filter(Kennel.id == kid).first()
    if not k: raise HTTPException(status_code=404, detail="笼位不存在")
    for key, val in data.dict().items(): setattr(k, key, val)
    db.commit(); db.refresh(k); return k

@router.delete("/{kid}")
def delete_kennel(kid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    k = db.query(Kennel).filter(Kennel.id == kid).first()
    if not k: raise HTTPException(status_code=404, detail="笼位不存在")
    db.delete(k); db.commit()
    return {"message": "笼位已删除"}

@router.post("/{kid}/status")
def update_status(kid: int, status: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    k = db.query(Kennel).filter(Kennel.id == kid).first()
    if not k: raise HTTPException(status_code=404, detail="笼位不存在")
    k.status = status; db.commit()
    return {"message": "状态已更新"}
