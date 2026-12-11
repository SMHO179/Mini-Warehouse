from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product
from pydantic import BaseModel
from typing import Optional
from uuid import UUID

router = APIRouter(prefix="/products", tags=["Products"])

class ProductCreate(BaseModel):
    name: str
    sku: Optional[str] = None
    category_id: Optional[UUID] = None
    unit: str = "عدد"
    quantity: int = 0
    min_stock: int = 0
    location: Optional[str] = None

@router.get("/")
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.IsDeleted == False).all()
    return products

@router.post("/")
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(
        Name=product.name, Sku=product.sku, CategoryId=product.category_id,
        Unit=product.unit, Quantity=product.quantity, MinStock=product.min_stock,
        Location=product.location
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return {"message": "محصول با موفقیت اضافه شد", "id": new_product.Id}