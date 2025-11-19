CREATE TABLE [dbo].[Dim_Date] (

	[Date_Key] int NULL, 
	[datekey_std] int NULL, 
	[date_clean] date NOT NULL, 
	[month_name_std] varchar(20) NULL, 
	[month_num_std] int NULL, 
	[year_std] int NULL
);