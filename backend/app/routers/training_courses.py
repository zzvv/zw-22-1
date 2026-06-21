from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import TrainingCourse
from app.schemas.schemas import TrainingCourseOut, TrainingCourseCreate
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[TrainingCourseOut])
def list_courses(category: Optional[str] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    q = db.query(TrainingCourse)
    if category: q = q.filter(TrainingCourse.category == category)
    return q.order_by(TrainingCourse.created_at.desc()).all()

@router.post("", response_model=TrainingCourseOut)
def create_course(data: TrainingCourseCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = TrainingCourse(**data.dict()); db.add(c); db.commit(); db.refresh(c); return c

@router.put("/{cid}", response_model=TrainingCourseOut)
def update_course(cid: int, data: TrainingCourseCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(TrainingCourse).filter(TrainingCourse.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="课程不存在")
    for k, v in data.dict().items(): setattr(c, k, v)
    db.commit(); db.refresh(c); return c

@router.delete("/{cid}")
def delete_course(cid: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    c = db.query(TrainingCourse).filter(TrainingCourse.id == cid).first()
    if not c: raise HTTPException(status_code=404, detail="课程不存在")
    db.delete(c); db.commit()
    return {"message": "课程已删除"}
