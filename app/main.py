from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import Base, engine
from .routers import contacts, import_export

app = FastAPI(title="Contacts App", version="1.5.1")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 使用启动事件确保表创建
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

# 路由
app.include_router(contacts.router)
app.include_router(import_export.router)

# 静态资源
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def root():
    return {"ok": True, "docs": "/docs", "ui": "/static/contacts/index.html"}