import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Unicode
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "Users"
    
    Id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    Username = Column(Unicode(50), unique=True, nullable=False)
    PasswordHash = Column(String(255), nullable=False)
    Role = Column(Unicode(10), nullable=False, default='staff')
    IsActive = Column(Boolean, default=True)
    CreatedAt = Column(DateTime, default=datetime.utcnow)

class Category(Base):
    __tablename__ = "Categories"
    
    Id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    Name = Column(Unicode(100), unique=True, nullable=False)
    Description = Column(Unicode(500), nullable=True)
    CreatedAt = Column(DateTime, default=datetime.utcnow)
    
    products = relationship("Product", back_populates="category")

class Product(Base):
    __tablename__ = "Products"
    
    Id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    Name = Column(Unicode(200), nullable=False)
    Sku = Column(String(50), unique=True, nullable=True)
    CategoryId = Column(UNIQUEIDENTIFIER, ForeignKey("Categories.Id"), nullable=True)
    Unit = Column(Unicode(20), nullable=False, default='عدد')
    Quantity = Column(Integer, default=0, nullable=False)
    MinStock = Column(Integer, default=0, nullable=False)
    Location = Column(Unicode(100), nullable=True)
    IsDeleted = Column(Boolean, default=False, nullable=False)
    CreatedAt = Column(DateTime, default=datetime.utcnow)
    UpdatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = relationship("Category", back_populates="products")
    transactions = relationship("Transaction", back_populates="product")

class Transaction(Base):
    __tablename__ = "Transactions"
    
    Id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    ProductId = Column(UNIQUEIDENTIFIER, ForeignKey("Products.Id"), nullable=False)
    Type = Column(String(3), nullable=False)
    Quantity = Column(Integer, nullable=False)
    Note = Column(Unicode(500), nullable=True)
    CreatedBy = Column(UNIQUEIDENTIFIER, ForeignKey("Users.Id"), nullable=False)
    CreatedAt = Column(DateTime, default=datetime.utcnow)
    
    product = relationship("Product", back_populates="transactions")
    user = relationship("User")