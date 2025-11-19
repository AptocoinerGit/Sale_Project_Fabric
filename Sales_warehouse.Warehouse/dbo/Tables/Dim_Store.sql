CREATE TABLE [dbo].[Dim_Store] (

	[store_key] int NOT NULL, 
	[store_id] int NOT NULL, 
	[store_name] varchar(100) NOT NULL, 
	[city] varchar(50) NULL, 
	[region] varchar(50) NULL, 
	[manager] varchar(100) NULL, 
	[phone] varchar(50) NULL
);