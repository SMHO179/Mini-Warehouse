USE MiniWarehouse;
GO

-- --- ۱. درج کاربر ادمین (رمز عبور: test) ---
INSERT INTO Users (Id, Username, PasswordHash, Role, IsActive) VALUES 
('11111111-1111-1111-1111-111111111111', 'admin', '$2b$12$ExNwbrmE7OUENaF5gpoe3ObJqXc4h8WykWCGpJ4ISVlZJZxaliO1W', 'admin', 1);
GO

-- --- ۲. درج کاربر کارمند تستی (رمز عبور: test) ---
INSERT INTO Users (Id, Username, PasswordHash, Role, IsActive) VALUES 
('33333333-3333-3333-3333-333333333333', 'staff1', '$2b$12$ExNwbrmE7OUENaF5gpoe3ObJqXc4h8WykWCGpJ4ISVlZJZxaliO1W', 'staff', 1);
GO

-- --- ۳. درج دسته‌بندی ---
INSERT INTO Categories (Id, Name, Description) VALUES 
('22222222-2222-2222-2222-222222222222', N'مواد غذایی', N'خوراکی و نوشیدنی');
GO

-- --- ۴. درج محصولات تستی ---
INSERT INTO Products (Name, Sku, CategoryId, Unit, Quantity, MinStock, Location) VALUES 
(N'چای', 'FOOD-001', '22222222-2222-2222-2222-222222222222', N'بسته', 50, 10, N'قفسه A1'),
(N'قهوه', 'FOOD-002', '22222222-2222-2222-2222-222222222222', N'بسته', 3, 5, N'قفسه A2');
GO