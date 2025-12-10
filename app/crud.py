from sqlalchemy.orm import Session
from typing import Optional, Tuple
from . import models, schemas

def create_contact(db: Session, data: schemas.ContactCreate) -> models.Contact:
    contact = models.Contact(
        name=data.name,
        primary_email=data.primary_email,
        primary_phone=data.primary_phone,
        is_favorite=data.is_favorite,
    )
    for m in data.methods:
        contact.methods.append(models.ContactMethod(**m.dict()))
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def list_contacts(db: Session, q: Optional[str], favorite: Optional[bool], skip: int, limit: int) -> Tuple[int, list]:
    query = db.query(models.Contact)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (models.Contact.name.ilike(like))
            | (models.Contact.primary_email.ilike(like))
            | (models.Contact.primary_phone.ilike(like))
        )
    if favorite is not None:
        query = query.filter(models.Contact.is_favorite == favorite)
    total = query.count()
    items = query.order_by(models.Contact.created_at.desc(), models.Contact.id.desc()).offset(skip).limit(limit).all()
    return total, items

def get_contact(db: Session, contact_id: int):
    return db.query(models.Contact).filter(models.Contact.id == contact_id).first()

def update_contact(db: Session, contact: models.Contact, data: schemas.ContactUpdate) -> models.Contact:
    for field, value in data.dict(exclude_unset=True, exclude={"methods"}).items():
        setattr(contact, field, value)
    if data.methods is not None:
        contact.methods.clear()
        for m in data.methods:
            contact.methods.append(models.ContactMethod(**m.dict()))
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def delete_contact(db: Session, contact: models.Contact):
    db.delete(contact)
    db.commit()

def toggle_favorite(db: Session, contact: models.Contact, value: bool) -> models.Contact:
    contact.is_favorite = value
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def add_contact_method(db: Session, contact: models.Contact, data: schemas.ContactMethodCreate) -> models.ContactMethod:
    cm = models.ContactMethod(contact_id=contact.id, **data.dict())
    db.add(cm)
    db.commit()
    db.refresh(cm)
    return cm

def get_contact_method(db: Session, method_id: int):
    return db.query(models.ContactMethod).filter(models.ContactMethod.id == method_id).first()

def update_contact_method(db: Session, cm: models.ContactMethod, data: schemas.ContactMethodUpdate) -> models.ContactMethod:
    for k, v in data.dict(exclude_unset=True).items():
        setattr(cm, k, v)
    db.add(cm)
    db.commit()
    db.refresh(cm)
    return cm

def delete_contact_method(db: Session, cm: models.ContactMethod):
    db.delete(cm)
    db.commit()