from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Pet, Customer
from app.schemas.schemas import PetOut, PetCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[PetOut])
def list_pets(owner_id: Optional[int] = None, q: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    query = db.query(Pet)
    if owner_id: query = query.filter(Pet.owner_id == owner_id)
    if q: query = query.filter(Pet.name.contains(q))
    return query.order_by(Pet.created_at.desc()).all()

@router.post("", response_model=PetOut)
def create_pet(data: PetCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    owner = db.query(Customer).filter(Customer.id == data.owner_id).first()
    if not owner: raise HTTPException(status_code=404, detail="主人不存在")
    p = Pet(**data.dict()); db.add(p); db.commit(); db.refresh(p); return p

@router.put("/{pid}", response_model=PetOut)
def update_pet(pid: int, data: PetCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = db.query(Pet).filter(Pet.id == pid).first()
    if not p: raise HTTPException(status_code=404, detail="宠物不存在")
    for k, v in data.dict().items(): setattr(p, k, v)
    db.commit(); db.refresh(p); return p

@router.delete("/{pid}")
def delete_pet(pid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    p = db.query(Pet).filter(Pet.id == pid).first()
    if not p: raise HTTPException(status_code=404, detail="宠物不存在")
    db.delete(p); db.commit()
    return {"message": "宠物已删除"}
