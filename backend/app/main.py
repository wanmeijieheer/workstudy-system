from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import engine, SessionLocal
from .models import Base
from .seed import init_seed
from .routes import router, _prune_old_shifts

app = FastAPI(title="校园勤工助学岗位排班与薪酬管理系统")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
db = SessionLocal()
init_seed(db)
_prune_old_shifts(db)
db.close()

app.include_router(router)


@app.get("/")
def root():
    return {"app": "勤工助学排班与薪酬管理系统", "docs": "/docs"}
