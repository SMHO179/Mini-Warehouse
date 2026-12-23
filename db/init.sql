-- ============================================
-- Mini Warehouse System - Full Database Init
-- ============================================

-- ساخت دیتابیس
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = N'MiniWarehouse')
BEGIN
    CREATE DATABASE MiniWarehouse;
END
GO

USE MiniWarehouse;
GO

-- ساخت جدول Users
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Users' AND xtype='U')
BEGIN
    CREATE TABLE Users (
        Id            UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
        Username      NVARCHAR(50)     NOT NULL UNIQUE,
        PasswordHash  NVARCHAR(255)    NOT NULL,
        Role          NVARCHAR(10)     NOT NULL DEFAULT N'staff',
        IsActive      BIT              NOT NULL DEFAULT 1,
        CreatedAt     DATETIME2        NOT NULL DEFAULT SYSDATETIME(),
        CONSTRAINT CK_Users_Role CHECK (Role IN (N'admin', N'staff'))
    );
END
GO

-- ساخت جدول Categories
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Categories' AND xtype='U')
BEGIN
    CREATE TABLE Categories (
        Id           UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
        Name         NVARCHAR(100)    NOT NULL UNIQUE,
        Description  NVARCHAR(500)    NULL,
        CreatedAt    DATETIME2        NOT NULL DEFAULT SYSDATETIME()
    );
END
GO

-- ساخت جدول Products
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Products' AND xtype='U')
BEGIN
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
END
GO

-- ساخت جدول Transactions
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Transactions' AND xtype='U')
BEGIN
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
END
GO

-- درج کاربر ادمین پیش‌فرض (رمز: test)
IF NOT EXISTS (SELECT * FROM Users WHERE Username = 'admin')
BEGIN
    INSERT INTO Users (Id, Username, PasswordHash, Role, IsActive) VALUES 
    ('11111111-1111-1111-1111-111111111111', 'admin', '$2b$12$ExNwbrmE7OUENaF5gpoe3ObJqXc4h8WykWCGpJ4ISVlZJZxaliO1W', 'admin', 1);
END
GO

-- درج دسته‌بندی پیش‌فرض
IF NOT EXISTS (SELECT * FROM Categories WHERE Name = N'مواد غذایی')
BEGIN
    INSERT INTO Categories (Id, Name, Description) VALUES 
    ('22222222-2222-2222-2222-222222222222', N'مواد غذایی', N'خوراکی و نوشیدنی');
END
GO