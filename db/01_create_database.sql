-- ============================================
-- Mini Warehouse System - Full Database Schema
-- ============================================

CREATE DATABASE MiniWarehouse;
GO
USE MiniWarehouse;
GO

-- ---------- Users ----------
CREATE TABLE Users (
    Id            UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
    Username      NVARCHAR(50)     NOT NULL UNIQUE,
    PasswordHash  NVARCHAR(255)    NOT NULL,
    Role          NVARCHAR(10)     NOT NULL DEFAULT N'staff',
    IsActive      BIT              NOT NULL DEFAULT 1,
    CreatedAt     DATETIME2        NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT CK_Users_Role CHECK (Role IN (N'admin', N'staff'))
);
GO

-- ---------- Categories ----------
CREATE TABLE Categories (
    Id           UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
    Name         NVARCHAR(100)    NOT NULL UNIQUE,
    Description  NVARCHAR(500)    NULL,
    CreatedAt    DATETIME2        NOT NULL DEFAULT SYSDATETIME()
);
GO

-- ---------- Products ----------
CREATE TABLE Products (
    Id          UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
    Name        NVARCHAR(200)    NOT NULL,
    Sku         NVARCHAR(50)     NULL UNIQUE,
    CategoryId  UNIQUEIDENTIFIER NULL,
    Unit        NVARCHAR(20)     NOT NULL DEFAULT N'عدد',
    Quantity    INT              NOT NULL DEFAULT 0,
    MinStock    INT              NOT NULL DEFAULT 0,
    Location    NVARCHAR(100)    NULL,
    IsDeleted   BIT              NOT NULL DEFAULT 0,
    CreatedAt   DATETIME2        NOT NULL DEFAULT SYSDATETIME(),
    UpdatedAt   DATETIME2        NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT FK_Products_Category FOREIGN KEY (CategoryId) REFERENCES Categories(Id),
    CONSTRAINT CK_Products_Quantity CHECK (Quantity >= 0),
    CONSTRAINT CK_Products_MinStock CHECK (MinStock >= 0)
);
GO

CREATE INDEX IX_Products_Name     ON Products(Name);
CREATE INDEX IX_Products_Sku      ON Products(Sku);
CREATE INDEX IX_Products_LowStock ON Products(Quantity, MinStock) WHERE IsDeleted = 0;
GO

-- ---------- Transactions ----------
CREATE TABLE Transactions (
    Id          UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
    ProductId   UNIQUEIDENTIFIER NOT NULL,
    Type        NVARCHAR(3)      NOT NULL,
    Quantity    INT              NOT NULL,
    Note        NVARCHAR(500)    NULL,
    CreatedBy   UNIQUEIDENTIFIER NOT NULL,
    CreatedAt   DATETIME2        NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT FK_Transactions_Product FOREIGN KEY (ProductId) REFERENCES Products(Id),
    CONSTRAINT FK_Transactions_User    FOREIGN KEY (CreatedBy) REFERENCES Users(Id),
    CONSTRAINT CK_Transactions_Type     CHECK (Type IN ('IN','OUT')),
    CONSTRAINT CK_Transactions_Qty      CHECK (Quantity > 0)
);
GO

CREATE INDEX IX_Transactions_Product ON Transactions(ProductId);
CREATE INDEX IX_Transactions_Date    ON Transactions(CreatedAt);
GO

-- ---------- Trigger: جلوگیری از منفی شدن موجودی ----------
CREATE TRIGGER TR_Products_NoNegativeStock
ON Products
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted WHERE Quantity < 0)
    BEGIN
        RAISERROR(N'موجودی نمی‌تواند منفی شود.', 16, 1);
        ROLLBACK TRANSACTION;
    END
END;
GO

-- ---------- View: محصولات کم‌موجودی ----------
CREATE VIEW vw_LowStockProducts AS
SELECT Id, Name, Sku, Quantity, MinStock, Unit, Location
FROM Products
WHERE IsDeleted = 0 AND Quantity < MinStock;
GO