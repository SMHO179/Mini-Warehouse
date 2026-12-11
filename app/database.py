import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# خواندن تنظیمات از فایل .env
load_dotenv()

DB_SERVER = os.getenv("DB_SERVER", r"localhost\SQLEXPRESS")
DB_NAME = os.getenv("DB_NAME", "MiniWarehouse")

# رشته اتصال به SQL Server با استفاده از Windows Authentication
SQLALCHEMY_DATABASE_URL = (
    f"mssql+pyodbc://@{DB_SERVER}/{DB_NAME}?"
    "driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# تابعی برای باز و بسته کردن خودکار اتصال در هر درخواست
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()