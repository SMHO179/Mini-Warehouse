import os
from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from app.database import engine, Base, get_db
from app.routes import auth, products, inventory, reports
from app.models import User, Product, Transaction, Category
from app.auth_utils import require_admin
from passlib.context import CryptContext
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
import uuid
import io
import csv
from dotenv import load_dotenv
from sqlalchemy import or_

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini Warehouse System", version="2.0.0")
secret_key = os.getenv("SECRET_KEY", "fallback-secret-key")
app.add_middleware(SessionMiddleware, secret_key=secret_key)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(reports.router)

# --- صفحات ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={})

@app.post("/login", response_class=HTMLResponse)
async def login_submit(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.Username == username).first()
    
    if not user or not pwd_context.verify(password, user.PasswordHash):
        return templates.TemplateResponse(request=request, name="login.html", context={"error": "نام کاربری یا رمز عبور اشتباه است!"})
    
    if not user.IsActive:
        return templates.TemplateResponse(request=request, name="login.html", context={"error": "حساب کاربری شما غیرفعال شده است. با مدیر سیستم تماس بگیرید."})
    
    request.session["user_id"] = str(user.Id)
    request.session["username"] = user.Username
    request.session["role"] = user.Role
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

# --- داشبورد ---
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request, page: int = 1, search: str = "", db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    low_stock_count = db.query(Product).filter(Product.Quantity < Product.MinStock, Product.IsDeleted == False).count()
    
    per_page = 5
    query = db.query(Product).options(joinedload(Product.category)).filter(Product.IsDeleted == False)
    
    if search:
        query = query.filter(
            or_(
                Product.Name.contains(search),
                Product.Sku.contains(search),
                Product.Location.contains(search)
            )
        )
    
    total_products = query.count()
    total_pages = (total_products + per_page - 1) // per_page
    if total_pages == 0:
        total_pages = 1
    
    products = query.order_by(Product.CreatedAt.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    # داده‌های نمودار (همه محصولات)
    all_products = db.query(Product).filter(Product.IsDeleted == False).all()
    chart_labels = [p.Name for p in all_products]
    chart_data = [p.Quantity for p in all_products]
    
    return templates.TemplateResponse(
        request=request, 
        name="dashboard.html", 
        context={
            "username": request.session.get("username"), 
            "products": products,
            "page": page,
            "total_pages": total_pages,
            "search": search,
            "role": request.session.get("role"),
            "low_stock_count": low_stock_count,
            "chart_labels": chart_labels,
            "chart_data": chart_data
        }
    )

# --- مدیریت دسته‌بندی‌ها ---
@app.get("/categories", response_class=HTMLResponse)
async def categories_page(request: Request, db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    categories = db.query(Category).all()
    return templates.TemplateResponse(request=request, name="categories.html", context={"categories": categories})

@app.post("/categories", response_class=HTMLResponse)
async def add_category_submit(request: Request, name: str = Form(...), description: str = Form(None), db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    new_category = Category(Name=name, Description=description)
    try:
        db.add(new_category)
        db.commit()
    except IntegrityError:
        db.rollback()
        categories = db.query(Category).all()
        return templates.TemplateResponse(
            request=request, name="categories.html", 
            context={"categories": categories, "error": "این دسته‌بندی قبلاً ثبت شده است."}
        )
    return RedirectResponse(url="/categories", status_code=status.HTTP_303_SEE_OTHER)

# --- مدیریت کاربران ---
@app.get("/users", response_class=HTMLResponse)
async def users_page(request: Request, db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    users = db.query(User).all()
    return templates.TemplateResponse(request=request, name="users.html", context={"users": users, "current_user_id": request.session.get("user_id")})

@app.get("/add-user", response_class=HTMLResponse)
async def add_user_page(request: Request, admin: bool = Depends(require_admin)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request, name="add_user.html", context={})

@app.post("/add-user", response_class=HTMLResponse)
async def add_user_submit(
    request: Request, username: str = Form(...), password: str = Form(...), 
    role: str = Form(...), db: Session = Depends(get_db), admin: bool = Depends(require_admin)
):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    hashed_password = pwd_context.hash(password)
    new_user = User(Username=username, PasswordHash=hashed_password, Role=role, IsActive=True)
    
    try:
        db.add(new_user)
        db.commit()
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse(
            request=request, name="add_user.html", 
            context={"error": "این نام کاربری قبلاً ثبت شده است."}
        )
    
    return RedirectResponse(url="/users", status_code=status.HTTP_303_SEE_OTHER)

@app.post("/toggle-user-status/{user_id}")
async def toggle_user_status(request: Request, user_id: str, db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    user = db.query(User).filter(User.Id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="کاربر پیدا نشد")
    
    if str(user.Id) == request.session.get("user_id"):
        raise HTTPException(status_code=400, detail="شما نمی‌توانید وضعیت حساب خودتان را تغییر دهید.")
    
    user.IsActive = not user.IsActive
    db.commit()
    return RedirectResponse(url="/users", status_code=status.HTTP_303_SEE_OTHER)

@app.post("/delete-user/{user_id}")
async def delete_user(request: Request, user_id: str, db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    user = db.query(User).filter(User.Id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="کاربر پیدا نشد")
    
    if str(user.Id) == request.session.get("user_id"):
        raise HTTPException(status_code=400, detail="شما نمی‌توانید حساب کاربری خودتان را حذف کنید.")
    
    db.delete(user)
    db.commit()
    return RedirectResponse(url="/users", status_code=status.HTTP_303_SEE_OTHER)

# --- افزودن محصول ---
@app.get("/add-product", response_class=HTMLResponse)
async def add_product_page(request: Request, db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    categories = db.query(Category).all()
    return templates.TemplateResponse(request=request, name="add_product.html", context={"categories": categories})

@app.post("/add-product", response_class=HTMLResponse)
async def add_product_submit(
    request: Request, name: str = Form(...), sku: str = Form(None), category_id: str = Form(None), 
    unit: str = Form(...), quantity: int = Form(...), min_stock: int = Form(...), 
    location: str = Form(None), db: Session = Depends(get_db)
):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    if not sku or sku.strip() == "":
        sku = f"AUTO-{str(uuid.uuid4())[:8].upper()}"
    
    new_product = Product(
        Name=name, Sku=sku, CategoryId=category_id if category_id else None, 
        Unit=unit, Quantity=quantity, MinStock=min_stock, Location=location
    )
    
    try:
        db.add(new_product)
        db.commit()
    except IntegrityError:
        db.rollback()
        categories = db.query(Category).all()
        return templates.TemplateResponse(
            request=request, name="add_product.html", 
            context={"error": "کد کالا (SKU) وارد شده تکراری است. لطفاً کد دیگری وارد کنید.", "categories": categories}
        )
    
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)

# --- ویرایش محصول ---
@app.get("/edit-product/{product_id}", response_class=HTMLResponse)
async def edit_product_page(request: Request, product_id: str, db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    product = db.query(Product).filter(Product.Id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    categories = db.query(Category).all()
    return templates.TemplateResponse(request=request, name="edit_product.html", context={"product": product, "categories": categories})

@app.post("/edit-product/{product_id}", response_class=HTMLResponse)
async def edit_product_submit(
    request: Request, product_id: str, name: str = Form(...), sku: str = Form(None), 
    category_id: str = Form(None), unit: str = Form(...), min_stock: int = Form(...), 
    location: str = Form(None), db: Session = Depends(get_db)
):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    product = db.query(Product).filter(Product.Id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    product.Name = name
    product.Sku = sku
    product.CategoryId = category_id if category_id else None
    product.Unit = unit
    product.MinStock = min_stock
    product.Location = location
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        categories = db.query(Category).all()
        return templates.TemplateResponse(
            request=request, name="edit_product.html", 
            context={"product": product, "categories": categories, "error": "کد کالا (SKU) وارد شده تکراری است."}
        )
    
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)

# --- حذف محصول ---
@app.post("/delete-product/{product_id}")
async def delete_product_submit(request: Request, product_id: str, db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    product = db.query(Product).filter(Product.Id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    
    if product.Quantity > 0:
        raise HTTPException(status_code=400, detail="حذف محصول فقط در صورت موجودی صفر مجاز است")
    
    product.IsDeleted = True
    db.commit()
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)

# --- عملیات انبار ---
@app.get("/inventory-action/{product_id}/{action_type}", response_class=HTMLResponse)
async def inventory_action_page(request: Request, product_id: str, action_type: str, db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    product = db.query(Product).filter(Product.Id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")
    title = "ورود کالا" if action_type == "IN" else "خروج کالا"
    return templates.TemplateResponse(request=request, name="inventory_action.html", context={"product": product, "action_type": action_type, "title": title})

@app.post("/inventory-action/{product_id}/{action_type}", response_class=HTMLResponse)
async def inventory_action_submit(
    request: Request, product_id: str, action_type: str, 
    quantity: int = Form(...), note: str = Form(None), db: Session = Depends(get_db)
):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    product = db.query(Product).filter(Product.Id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="محصول پیدا نشد")

    if action_type == "IN":
        product.Quantity += quantity
    else:
        if product.Quantity < quantity:
            raise HTTPException(status_code=400, detail="موجودی کافی نیست")
        product.Quantity -= quantity

    new_transaction = Transaction(ProductId=product_id, Type=action_type, Quantity=quantity, Note=note, CreatedBy=request.session["user_id"])
    db.add(new_transaction)
    db.commit()
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)

# --- صفحه گزارش‌ها ---
@app.get("/reports-page", response_class=HTMLResponse)
async def reports_page(request: Request, db: Session = Depends(get_db)):
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    low_stock = db.query(Product).filter(Product.Quantity < Product.MinStock, Product.IsDeleted == False).all()
    transactions = db.query(Transaction).order_by(Transaction.CreatedAt.desc()).limit(20).all()
    
    return templates.TemplateResponse(
        request=request, name="reports.html", 
        context={"low_stock_products": low_stock, "transactions": transactions}
    )

# --- خروجی CSV ---
@app.get("/export-low-stock")
async def export_low_stock(db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    low_stock = db.query(Product).filter(Product.Quantity < Product.MinStock, Product.IsDeleted == False).all()
    output = io.StringIO()
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(["نام محصول", "کد کالا", "موجودی فعلی", "حداقل موجودی", "واحد"])
    for p in low_stock:
        writer.writerow([p.Name, p.Sku, p.Quantity, p.MinStock, p.Unit])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=low_stock_report.csv"})

@app.get("/export-transactions")
async def export_transactions(db: Session = Depends(get_db), admin: bool = Depends(require_admin)):
    transactions = db.query(Transaction).order_by(Transaction.CreatedAt.desc()).all()
    output = io.StringIO()
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(["تاریخ", "نوع تراکنش", "مقدار", "توضیحات"])
    for t in transactions:
        writer.writerow([t.CreatedAt.strftime('%Y-%m-%d %H:%M'), t.Type, t.Quantity, t.Note or ''])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=transactions_report.csv"})

# --- مدیریت خطاها ---
@app.exception_handler(status.HTTP_404_NOT_FOUND)
async def not_found_exception_handler(request: Request, exc: HTTPException):
    return templates.TemplateResponse(
        request=request, name="error.html", 
        context={"status_code": 404, "error_title": "صفحه پیدا نشد", "error_message": "آدرسی که وارد کرده‌اید وجود ندارد یا حذف شده است."},
        status_code=404
    )

@app.exception_handler(status.HTTP_403_FORBIDDEN)
async def forbidden_exception_handler(request: Request, exc: HTTPException):
    return templates.TemplateResponse(
        request=request, name="error.html", 
        context={"status_code": 403, "error_title": "دسترسی غیرمجاز", "error_message": "شما اجازه دسترسی به این بخش را ندارید."},
        status_code=403
    )