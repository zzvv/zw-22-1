from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from app.core.database import get_db
from app.models.models import Boarding, Pet, Kennel
from app.schemas.schemas import BoardingOut, BoardingCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[BoardingOut])
def list_boardings(status: Optional[str] = None, pet_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Boarding)
    if status: q = q.filter(Boarding.status == status)
    if pet_id: q = q.filter(Boarding.pet_id == pet_id)
    return q.order_by(Boarding.check_in.desc()).all()

@router.post("", response_model=BoardingOut)
def create_boarding(data: BoardingCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    pet = db.query(Pet).filter(Pet.id == data.pet_id).first()
    if not pet: raise HTTPException(status_code=404, detail="宠物不存在")
    kennel = db.query(Kennel).filter(Kennel.id == data.kennel_id).first()
    if not kennel: raise HTTPException(status_code=404, detail="笼位不存在")
    b = Boarding(**data.dict()); db.add(b); db.commit(); db.refresh(b)
    kennel.status = 'occupied'; db.commit()
    return b

@router.put("/{bid}/checkout", response_model=BoardingOut)
def checkout(bid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    b = db.query(Boarding).filter(Boarding.id == bid).first()
    if not b: raise HTTPException(status_code=404, detail="寄养记录不存在")
    b.check_out = datetime.now()
    b.status = 'checked_out'
    if b.check_in and b.check_out:
        days = max(1, (b.check_out - b.check_in).days + 1)
        b.total_fee = b.daily_fee * days
    if b.kennel:
        b.kennel.status = 'available'
    db.commit(); db.refresh(b); return b

@router.delete("/{bid}")
def delete_boarding(bid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    b = db.query(Boarding).filter(Boarding.id == bid).first()
    if not b: raise HTTPException(status_code=404, detail="寄养记录不存在")
    if b.kennel: b.kennel.status = 'available'
    db.delete(b); db.commit()
    return {"message": "寄养记录已删除"}
