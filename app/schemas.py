from typing import Optional, List
from pydantic import BaseModel, Field

# ---------------- ContactMethod ----------------
class ContactMethodBase(BaseModel):
    type: str = Field(pattern="^(phone|email|social|address|other)$")
    value: str
    label: Optional[str] = None
    preferred: bool = False

class ContactMethodCreate(ContactMethodBase):
    pass

class ContactMethodUpdate(BaseModel):
    type: Optional[str] = Field(default=None, pattern="^(phone|email|social|address|other)$")
    value: Optional[str] = None
    label: Optional[str] = None
    preferred: Optional[bool] = None

class ContactMethodOut(ContactMethodBase):
    id: int
    class Config:
        from_attributes = True  # Pydantic v2: 允许从 ORM 对象构造

# ---------------- Contact ----------------
class ContactBase(BaseModel):
    name: str
    primary_email: Optional[str] = None
    primary_phone: Optional[str] = None
    is_favorite: bool = False

class ContactCreate(ContactBase):
    methods: List[ContactMethodCreate] = []

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    primary_email: Optional[str] = None
    primary_phone: Optional[str] = None
    is_favorite: Optional[bool] = None
    methods: Optional[List[ContactMethodCreate]] = None

class ContactOut(ContactBase):
    id: int
    methods: List[ContactMethodOut] = []
    class Config:
        from_attributes = True

# ---------------- Pagination ----------------
class ContactListOut(BaseModel):
    total: int
    page: int
    size: int
    items: List[ContactOut]