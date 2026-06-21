from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import TrainingSession, TrainingOrder, Staff
from app.schemas.schemas import TrainingSessionOut, TrainingSessionCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[TrainingSessionOut])
def list_sessions(order_id: Optional[int] = None, trainer_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(TrainingSession)
    if order_id: q = q.filter(TrainingSession.order_id == order_id)
    if trainer_id: q = q.filter(TrainingSession.trainer_id == trainer_id)
    return q.order_by(TrainingSession.session_date.asc()).all()

@router.post("", response_model=TrainingSessionOut)
def create_session(data: TrainingSessionCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    order = db.query(TrainingOrder).filter(TrainingOrder.id == data.order_id).first()
    if not order: raise HTTPException(status_code=404, detail="训练订单不存在")
    trainer = db.query(Staff).filter(Staff.id == data.trainer_id).first()
    if not trainer: raise HTTPException(status_code=404, detail="教练不存在")
    s = TrainingSession(**data.dict()); db.add(s)
    order.used_sessions = db.query(TrainingSession).filter(TrainingSession.order_id == order.id).count() + 1
    if order.used_sessions >= order.total_sessions:
        order.status = 'completed'
    db.commit(); db.refresh(s); return s

@router.put("/{sid}", response_model=TrainingSessionOut)
def update_session(sid: int, data: TrainingSessionCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = db.query(TrainingSession).filter(TrainingSession.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="课时记录不存在")
    for k, v in data.dict().items(): setattr(s, k, v)
    db.commit(); db.refresh(s); return s

@router.delete("/{sid}")
def delete_session(sid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = db.query(TrainingSession).filter(TrainingSession.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="课时记录不存在")
    order = s.order
    db.delete(s); db.commit()
    order.used_sessions = db.query(TrainingSession).filter(TrainingSession.order_id == order.id).count()
    if order.used_sessions < order.total_sessions:
        order.status = 'active'
    db.commit()
    return {"message": "课时记录已删除"}
