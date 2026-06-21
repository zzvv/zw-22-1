from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.models import DailyCare, Boarding
from app.schemas.schemas import DailyCareOut, DailyCareCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[DailyCareOut])
def list_cares(boarding_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(DailyCare).filter(DailyCare.boarding_id == boarding_id).order_by(DailyCare.care_date.desc()).all()

@router.post("", response_model=DailyCareOut)
def create_care(data: DailyCareCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    b = db.query(Boarding).filter(Boarding.id == data.boarding_id).first()
    if not b: raise HTTPException(status_code=404, detail="寄养记录不存在")
    c = DailyCare(**data.dict()); db.add(c); db.commit(); db.refresh(c); return c

@router.put("/{cid}", response_model=DailyCareOut)
def update_care(cid: int, data: DailyCareCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(DailyCare).filter(DailyCare.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="护理记录不存在")
    for k, v in data.dict().items(): setattr(c, k, v)
    db.commit(); db.refresh(c); return c

@router.delete("/{cid}")
def delete_care(cid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(DailyCare).filter(DailyCare.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="护理记录不存在")
    db.delete(c); db.commit()
    return {"message": "护理记录已删除"}
