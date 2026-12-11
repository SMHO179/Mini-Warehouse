from fastapi import FastAPI
from app.database import engine, Base
from app.routes import auth, products, inventory

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mini Warehouse System",
    description="سیستم مدیریت انبار کوچک - آرش",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(inventory.router)

@app.get("/")
def read_root():
    return {"message": "به سامانه انبار کوچک خوش آمدید! برای مشاهده مستندات به /docs بروید."}