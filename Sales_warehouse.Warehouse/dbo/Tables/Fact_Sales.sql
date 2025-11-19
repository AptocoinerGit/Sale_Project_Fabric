CREATE TABLE [dbo].[Fact_Sales] (

	[sales_key] int NOT NULL, 
	[product_key] int NULL, 
	[store_key] int NULL, 
	[datekey_std] int NULL, 
	[quantity] int NOT NULL, 
	[revenue] decimal(10,2) NOT NULL, 
	[cost] decimal(10,2) NOT NULL, 
	[profit] decimal(10,2) NOT NULL
);