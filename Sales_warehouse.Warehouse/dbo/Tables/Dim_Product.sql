CREATE TABLE [dbo].[Dim_Product] (

	[product_key] int NOT NULL, 
	[product_id] varchar(50) NULL, 
	[product_name] varchar(100) NOT NULL, 
	[category] varchar(50) NULL, 
	[subcategory] varchar(50) NULL, 
	[cost_price] decimal(10,2) NULL, 
	[selling_price] decimal(10,2) NULL
);