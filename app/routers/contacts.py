from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from .. import schemas, crud, models

router = APIRouter(prefix="/contacts", tags=["contacts"])

@router.get("", response_model=schemas.ContactListOut)
def list_contacts(
    q: Optional[str] = Query(default=None),
    favorite: Optional[bool] = Query(default=None),
    page: int = 1,
    size: int = 1000,
    db: Session = Depends(get_db),
):
    page = max(1, page)
    size = min(max(1, size), 2000)
    skip = (page - 1) * size
    total, items = crud.list_contacts(db, q, favorite, skip, size)
    # 直接返回 ORM 对象列表没问题，因为 response_model 已是 Pydantic 模型，且 from_attributes=True
    return {"total": total, "page": page, "size": size, "items": items}

@router.post("", response_model=schemas.ContactOut)
def create_contact(data: schemas.ContactCreate, db: Session = Depends(get_db)):
    return crud.create_contact(db, data)

@router.get("/{contact_id}", response_model=schemas.ContactOut)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    c = crud.get_contact(db, contact_id)
    if not c:
        raise HTTPException(404, "Contact not found")
    return c

@router.put("/{contact_id}", response_model=schemas.ContactOut)
def update_contact(contact_id: int, data: schemas.ContactUpdate, db: Session = Depends(get_db)):
    c = crud.get_contact(db, contact_id)
    if not c:
        raise HTTPException(404, "Contact not found")
    return crud.update_contact(db, c, data)

@router.delete("/{contact_id}")
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    c = crud.get_contact(db, contact_id)
    if not c:
        raise HTTPException(404, "Contact not found")
    crud.delete_contact(db, c)
    return {"ok": True}

@router.post("/{contact_id}/favorite", response_model=schemas.ContactOut)
def mark_favorite(contact_id: int, value: bool = True, db: Session = Depends(get_db)):
    c = crud.get_contact(db, contact_id)
    if not c:
        raise HTTPException(404, "Contact not found")
    return crud.toggle_favorite(db, c, value)

@router.post("/{contact_id}/methods", response_model=schemas.ContactMethodOut)
def add_method(contact_id: int, data: schemas.ContactMethodCreate, db: Session = Depends(get_db)):
    c = crud.get_contact(db, contact_id)
    if not c:
        raise HTTPException(404, "Contact not found")
    return crud.add_contact_method(db, c, data)

@router.put("/methods/{method_id}", response_model=schemas.ContactMethodOut)
def update_method(method_id: int, data: schemas.ContactMethodUpdate, db: Session = Depends(get_db)):
    cm = crud.get_contact_method(db, method_id)
    if not cm:
        raise HTTPException(404, "Contact method not found")
    return crud.update_contact_method(db, cm, data)

@router.delete("/methods/{method_id}")
def delete_method(method_id: int, db: Session = Depends(get_db)):
    cm = crud.get_contact_method(db, method_id)
    if not cm:
        raise HTTPException(404, "Contact method not found")
    crud.delete_contact_method(db, cm)
    return {"ok": True}

@router.get("/__health__")
def contacts_health(db: Session = Depends(get_db)):
    cnt = db.query(models.Contact).count()
    return {"ok": True, "count": cnt}