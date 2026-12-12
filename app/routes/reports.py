from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product, Transaction
from app.auth_utils import require_admin

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/low-stock")
def get_low_stock(db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    products = db.query(Product).filter(
        Product.Quantity < Product.MinStock, 
        Product.IsDeleted == False
    ).all()
    return {"count": len(products), "products": products}

@router.get("/transactions")
def get_transactions(db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    transactions = db.query(Transaction).order_by(Transaction.CreatedAt.desc()).all()
    return transactions