import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_read_main():
    """تست باز شدن صفحه اصلی (بدون لاگین)"""
    response = client.get("/")
    assert response.status_code == 200

def test_login_failure():
    """تست ورود با رمز اشتباه (باید خطا بده)"""
    response = client.post("/login", data={"username": "admin", "password": "wrongpass"})
    assert response.status_code == 200
    assert "نام کاربری یا رمز عبور اشتباه است!" in response.text

def test_api_unauthorized():
    """تست محافظت از API (بدون لاگین نباید دسترسی بده) - باید 401 بده"""
    response = client.get("/products/")
    assert response.status_code == 401
    assert "لطفاً ابتدا وارد سیستم شوید." in response.text

def test_reports_unauthorized():
    """تست محافظت از API گزارش‌ها (بدون لاگین) - باید 403 بده"""
    response = client.get("/reports/low-stock")
    assert response.status_code == 403

def test_login_success_and_access():
    """تست ورود موفق و دسترسی به داشبورد"""
    response = client.post("/login", data={"username": "admin", "password": "test"}, follow_redirects=True)
    assert response.status_code == 200
    assert "داشبورد" in response.text

def test_404_error_page():
    """تست نمایش صفحه خطای 404 سفارشی"""
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404
    assert "صفحه پیدا نشد" in response.text

def test_403_error_page():
    """تست نمایش صفحه خطای 403 سفارشی (با کاربر staff)"""
    # ابتدا با کاربر staff لاگین می‌کنیم
    client.post("/login", data={"username": "staff1", "password": "test"})
    # سپس سعی می‌کنیم به صفحه مدیریت کاربران برویم
    response = client.get("/users")
    assert response.status_code == 403
    assert "دسترسی غیرمجاز" in response.text