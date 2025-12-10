from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import BytesIO
from openpyxl import Workbook, load_workbook
from ..database import get_db
from .. import models

router = APIRouter(prefix="/io", tags=["import-export"])

HEADER = ["id","name","primary_email","primary_phone","is_favorite","methods(type:value;...)"]

@router.get("/export")
def export_contacts(db: Session = Depends(get_db)):
    wb = Workbook()
    ws = wb.active
    ws.title = "contacts"
    ws.append(HEADER)
    rows = db.query(models.Contact).all()
    for c in rows:
        methods_str = ";".join([f"{m.type}:{m.value}" for m in c.methods]) if c.methods else ""
        ws.append([c.id, c.name, c.primary_email, c.primary_phone, c.is_favorite, methods_str])
    stream = BytesIO()
    wb.save(stream)
    stream.seek(0)
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="contacts.xlsx"'},
    )

@router.post("/import")
def import_contacts(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".xlsx"):
        raise HTTPException(400, "Only .xlsx supported")
    wb = load_workbook(filename=BytesIO(file.file.read()))
    ws = wb.active
    header = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    if header != HEADER:
        raise HTTPException(400, f"Invalid header, expected: {HEADER}")

    created, updated = 0, 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        rid, name, email, phone, fav, methods_str = row
        if not name:
            continue
        contact = None
        if rid:
            contact = db.query(models.Contact).filter(models.Contact.id == int(rid)).first()
        if contact:
            contact.name = name
            contact.primary_email = email
            contact.primary_phone = phone
            contact.is_favorite = bool(fav)
            contact.methods.clear()
            updated += 1
        else:
            contact = models.Contact(
                name=name, primary_email=email, primary_phone=phone, is_favorite=bool(fav)
            )
            db.add(contact)
            db.flush()
            created += 1

        if methods_str:
            parts = [p.strip() for p in str(methods_str).split(";") if p.strip()]
            for p in parts:
                if ":" in p:
                    t, v = p.split(":", 1)
                    contact.methods.append(models.ContactMethod(type=t.strip(), value=v.strip()))

    db.commit()
    return {"created": created, "updated": updated}