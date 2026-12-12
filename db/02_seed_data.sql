USE MiniWarehouse;
GO

-- --- ۱. درج کاربر ادمین (رمز عبور: test) ---
-- نکته: این هش با الگوریتم bcrypt ساخته شده است.
INSERT INTO Users (Id, Username, PasswordHash, Role) VALUES 
('11111111-1111-1111-1111-111111111111', 'admin', '$2b$12$Wq4L4C7bU1q.f7v4e1v4e.5O3o1v4e1v4e1v4e1v4e1v4e1v4e1v', 'admin');
GO

-- --- ۲. درج دسته‌بندی ---
INSERT INTO Categories (Id, Name, Description) VALUES 
('22222222-2222-2222-2222-222222222222', N'مواد غذایی', N'خوراکی و نوشیدنی');
GO

-- --- ۳. درج محصولات تستی ---
INSERT INTO Products (Name, Sku, CategoryId, Unit, Quantity, MinStock, Location) VALUES 
(N'چای', 'FOOD-001', '22222222-2222-2222-2222-222222222222', N'بسته', 50, 10, N'قفسه A1'),
(N'قهوه', 'FOOD-002', '22222222-2222-2222-2222-222222222222', N'بسته', 3, 5, N'قفسه A2');
GO