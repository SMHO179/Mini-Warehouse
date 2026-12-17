from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import Product
from app.auth_utils import get_current_user, require_admin
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
import uuid

router = APIRouter(prefix="/products", tags=["Products"])

class ProductCreate(BaseModel):
    name: str
    sku: Optional[str] = None
    category_id: Optional[UUID] = None
    unit: str = "عدد"
    quantity: int = Field(..., ge=0)
    min_stock: int = Field(..., ge=0)
    location: Optional[str] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    category_id: Optional[UUID] = None
    unit: Optional[str] = None
    min_stock: Optional[int] = Field(None, ge=0)
    location: Optional[str] = None

@router.get("/")
def get_products(db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    products = db.query(Product).filter(Product.IsDeleted == False).all()
    return products

@router.post("/")
def create_product(product: ProductCreate, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    sku = product.sku
    if not sku or sku.strip() == "":
        sku = f"AUTO-{str(uuid.uuid4())[:8].upper()}"
    
    new_product = Product(
        Name=product.name, Sku=sku, CategoryId=product.category_id,
        Unit=product.unit, Quantity=product.quantity, MinStock=product.min_stock,
        Location=product.location
    )
    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        return {"message": "محصول با موفقیت اضافه شد", "id": new_product.Id}
    except IntegrityError as e:
        db.rollback()
        if "UQ__Products" in str(e):
            raise HTTPException(status_code=400, detail="کد کالا (SKU) وارد شده تکراری است.")
        elif "CK_Products_Quantity" in str(e) or "CK_Products_MinStock" in str(e):
            raise HTTPException(status_code=400, detail="مقدار موجودی یا حداقل موجودی نامعتبر است.")
        else:
            raise HTTPException(status_code=400, detail="خطا در ثبت محصول.")

@router.put("/{product_id}")
def update_product(product_id: UUID, product_data: ProductUpdate, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    product = db.query(Product).filter(Product.Id == product_id, Product.IsDeleted == False).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    update_data = product_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
    
    try:
        db.commit()
        db.refresh(product)
        return {"message": "محصول با موفقیت ویرایش شد", "product": product}
    except IntegrityError as e:
        db.rollback()
        if "UQ__Products" in str(e):
            raise HTTPException(status_code=400, detail="کد کالا (SKU) وارد شده تکراری است.")
        else:
            raise HTTPException(status_code=400, detail="خطا در ویرایش محصول.")

@router.delete("/{product_id}")
def delete_product(product_id: UUID, db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    product = db.query(Product).filter(Product.Id == product_id, Product.IsDeleted == False).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    if product.Quantity > 0:
        raise HTTPException(status_code=400, detail="حذف محصول فقط در صورت موجودی صفر مجاز است")
    
    product.IsDeleted = True
    db.commit()
    return {"message": "محصول با موفقیت حذف شد"}