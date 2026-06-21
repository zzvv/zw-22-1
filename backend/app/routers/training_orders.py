from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import TrainingOrder, Pet, TrainingCourse, Staff
from app.schemas.schemas import TrainingOrderOut, TrainingOrderCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[TrainingOrderOut])
def list_orders(status: Optional[str] = None, pet_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(TrainingOrder)
    if status: q = q.filter(TrainingOrder.status == status)
    if pet_id: q = q.filter(TrainingOrder.pet_id == pet_id)
    return q.order_by(TrainingOrder.created_at.desc()).all()

@router.post("", response_model=TrainingOrderOut)
def create_order(data: TrainingOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    pet = db.query(Pet).filter(Pet.id == data.pet_id).first()
    if not pet: raise HTTPException(status_code=404, detail="宠物不存在")
    course = db.query(TrainingCourse).filter(TrainingCourse.id == data.course_id).first()
    if not course: raise HTTPException(status_code=404, detail="课程不存在")
    trainer = db.query(Staff).filter(Staff.id == data.trainer_id).first()
    if not trainer: raise HTTPException(status_code=404, detail="教练不存在")
    order = TrainingOrder(**data.dict(), total_sessions=course.session_count)
    db.add(order); db.commit(); db.refresh(order); return order

@router.put("/{oid}", response_model=TrainingOrderOut)
def update_order(oid: int, data: TrainingOrderCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(TrainingOrder).filter(TrainingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    for k, v in data.dict().items(): setattr(o, k, v)
    db.commit(); db.refresh(o); return o

@router.delete("/{oid}")
def delete_order(oid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    o = db.query(TrainingOrder).filter(TrainingOrder.id == oid).first()
    if not o: raise HTTPException(status_code=404, detail="订单不存在")
    db.delete(o); db.commit()
    return {"message": "订单已删除"}
