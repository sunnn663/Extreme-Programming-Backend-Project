from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from .database import Base

class Contact(Base):
    __tablename__ = "contacts"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    primary_email = Column(String(255), nullable=True, index=True)
    primary_phone = Column(String(50), nullable=True, index=True)
    is_favorite = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    methods = relationship(
        "ContactMethod",
        cascade="all, delete-orphan",
        back_populates="contact",
        lazy="joined",
    )

class ContactMethod(Base):
    __tablename__ = "contact_methods"
    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(30), nullable=False)  # phone/email/social/address/other
    value = Column(String(255), nullable=False)
    label = Column(String(50), nullable=True)
    preferred = Column(Boolean, default=False, nullable=False)

    contact = relationship("Contact", back_populates="methods")