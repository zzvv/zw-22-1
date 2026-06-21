from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Staff
from app.schemas.schemas import StaffOut, StaffCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[StaffOut])
def list_staff(role: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(Staff)
    if role: q = q.filter(Staff.role == role)
    return q.order_by(Staff.created_at.desc()).all()

@router.post("", response_model=StaffOut)
def create_staff(data: StaffCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = Staff(**data.dict()); db.add(s); db.commit(); db.refresh(s); return s

@router.put("/{sid}", response_model=StaffOut)
def update_staff(sid: int, data: StaffCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = db.query(Staff).filter(Staff.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="员工不存在")
    for k, v in data.dict().items(): setattr(s, k, v)
    db.commit(); db.refresh(s); return s

@router.delete("/{sid}")
def delete_staff(sid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    s = db.query(Staff).filter(Staff.id == sid).first()
    if not s: raise HTTPException(status_code=404, detail="员工不存在")
    db.delete(s); db.commit()
    return {"message": "员工已删除"}
