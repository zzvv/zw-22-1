from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from app.core.database import get_db
from app.models.models import HealthRecord, Pet
from app.schemas.schemas import HealthRecordOut, HealthRecordCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[HealthRecordOut])
def list_records(pet_id: Optional[int] = None, record_type: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(HealthRecord)
    if pet_id: q = q.filter(HealthRecord.pet_id == pet_id)
    if record_type: q = q.filter(HealthRecord.record_type == record_type)
    return q.order_by(HealthRecord.record_date.desc()).all()

@router.post("", response_model=HealthRecordOut)
def create_record(data: HealthRecordCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    pet = db.query(Pet).filter(Pet.id == data.pet_id).first()
    if not pet: raise HTTPException(status_code=404, detail="宠物不存在")
    r = HealthRecord(**data.dict()); db.add(r); db.commit(); db.refresh(r); return r

@router.put("/{rid}", response_model=HealthRecordOut)
def update_record(rid: int, data: HealthRecordCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    r = db.query(HealthRecord).filter(HealthRecord.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="记录不存在")
    for k, v in data.dict().items(): setattr(r, k, v)
    db.commit(); db.refresh(r); return r

@router.delete("/{rid}")
def delete_record(rid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    r = db.query(HealthRecord).filter(HealthRecord.id == rid).first()
    if not r: raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(r); db.commit()
    return {"message": "记录已删除"}

@router.get("/reminders")
def reminders(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    today = date.today()
    q = db.query(HealthRecord).filter(HealthRecord.next_date <= today).order_by(HealthRecord.next_date.asc())
    return q.all()
