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

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    category_id: Optional[UUID] = None
    unit: Optional[str] = None
    min_stock: Optional[int] = None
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

@router.put("/{product_id}")
def update_product(product_id: UUID, product_data: ProductUpdate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.Id == product_id, Product.IsDeleted == False).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    # فقط فیلدهایی که فرستاده شدن رو آپدیت کن
    update_data = product_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
    
    db.commit()
    db.refresh(product)
    return {"message": "محصول با موفقیت ویرایش شد", "product": product}

@router.delete("/{product_id}")
def delete_product(product_id: UUID, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.Id == product_id, Product.IsDeleted == False).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    # قانون کسب‌وکار: حذف فقط در صورت موجودی صفر مجاز است
    if product.Quantity > 0:
        raise HTTPException(status_code=400, detail="حذف محصول فقط در صورت موجودی صفر مجاز است")
    
    # Soft Delete
    product.IsDeleted = True
    db.commit()
    return {"message": "محصول با موفقیت حذف شد"}