# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "a88036a1-6918-4513-9bdd-352e381e8139",
# META       "default_lakehouse_name": "Silver_LH",
# META       "default_lakehouse_workspace_id": "74e88b4c-f8a4-4451-95e1-00a622129102",
# META       "known_lakehouses": [
# META         {
# META           "id": "a88036a1-6918-4513-9bdd-352e381e8139"
# META         }
# META       ]
# META     }
# META   }
# META }

# MARKDOWN ********************

# Date Table

# CELL ********************

# MAGIC %%sql
# MAGIC     -- Drop target table if exists (optional, helpful during development)
# MAGIC     DROP TABLE IF EXISTS Silver_LH.Date_Data;
# MAGIC 
# MAGIC     -- 10) CREATE the target table by selecting from the CTEs
# MAGIC     CREATE TABLE Silver_LH.Date_Data
# MAGIC     USING DELTA
# MAGIC     AS
# MAGIC     WITH
# MAGIC     -- 1) Process Raw Date Data (from the original date file)
# MAGIC     -- We are removing the Sales_Dates CTE and the UNION step
# MAGIC     Raw_Dates AS (
# MAGIC         SELECT *
# MAGIC         FROM Bronze_LH.Raw_Date_Data
# MAGIC     ),
# MAGIC 
# MAGIC     -- 2) Your original logic to normalize month numbers (operating only on Raw_Dates)
# MAGIC     monthno_normalized AS (
# MAGIC         SELECT *, trim(coalesce(monthno, '')) AS monthno_raw,
# MAGIC             CASE
# MAGIC                 WHEN lower(trim(monthno)) IN ('one','jan','january','i') THEN '1'
# MAGIC                 WHEN lower(trim(monthno)) IN ('two','feb','february','ii') THEN '2'
# MAGIC                 WHEN lower(trim(monthno)) IN ('three','mar','march','iii') THEN '3'
# MAGIC                 WHEN lower(trim(monthno)) IN ('four','apr','april','iv') THEN '4'
# MAGIC                 WHEN lower(trim(monthno)) IN ('five','may','v') THEN '5'
# MAGIC                 WHEN lower(trim(monthno)) IN ('six','jun','june','vi') THEN '6'
# MAGIC                 WHEN lower(trim(monthno)) IN ('seven','jul','july','vii') THEN '7'
# MAGIC                 WHEN lower(trim(monthno)) IN ('eight','aug','august','viii') THEN '8'
# MAGIC                 WHEN lower(trim(monthno)) IN ('nine','sep','sept','september','ix') THEN '9'
# MAGIC                 WHEN lower(trim(monthno)) IN ('ten','oct','october','x') THEN '10'
# MAGIC                 WHEN lower(trim(monthno)) IN ('eleven','nov','november','xi') THEN '11'
# MAGIC                 WHEN lower(trim(monthno)) IN ('twelve','dec','december','xii') THEN '12'
# MAGIC                 ELSE regexp_replace(trim(monthno), '[^0-9]', '')
# MAGIC             END AS monthno_fixed
# MAGIC         FROM Raw_Dates
# MAGIC     ),
# MAGIC 
# MAGIC     -- 3) Your original logic to normalize the year
# MAGIC     year_normalized AS (
# MAGIC         SELECT *, trim(coalesce(yr, '')) AS yr_raw,
# MAGIC             CASE
# MAGIC                 WHEN yr IS NULL OR trim(yr) = '' THEN NULL
# MAGIC                 WHEN length(regexp_replace(trim(yr), '[^0-9]', '')) = 2
# MAGIC                     THEN concat('20', lpad(regexp_replace(trim(yr), '[^0-9]', ''), 2, '0'))
# MAGIC                 WHEN length(regexp_replace(trim(yr), '[^0-9]', '')) = 4
# MAGIC                     THEN regexp_replace(trim(yr), '[^0-9]', '')
# MAGIC                 ELSE NULL
# MAGIC             END AS year_fixed
# MAGIC         FROM monthno_normalized
# MAGIC     ),
# MAGIC 
# MAGIC     -- 4) Date parsing logic
# MAGIC     date_parsed AS (
# MAGIC         SELECT *,
# MAGIC             coalesce(
# MAGIC                 to_date(date, 'yyyy-MM-dd'), to_date(date, 'yyyyMMdd'), to_date(date, 'yyyy-M-d'),
# MAGIC                 to_date(date, 'MMMM d yyyy'), to_date(date, 'MMM d yyyy'), to_date(date, 'yyyy-MM'),
# MAGIC                 to_date(concat(year_fixed, '-', lpad(monthno_fixed, 2, '0'), '-01'), 'yyyy-MM-dd')
# MAGIC             ) AS date_clean_guess
# MAGIC         FROM year_normalized
# MAGIC     ),
# MAGIC 
# MAGIC     -- 5) Final date preparation
# MAGIC     final_prep AS (
# MAGIC         SELECT *,
# MAGIC             coalesce(
# MAGIC                 to_date(datekey, 'yyyy-MM-dd'), to_date(datekey, 'yyyyMMdd'),
# MAGIC                 CASE WHEN regexp_replace(coalesce(datekey, ''), '[^0-9]', '') RLIKE '^\\d{6}$'
# MAGIC                      THEN to_date(concat(substr(regexp_replace(datekey, '[^0-9]', ''),1,4), '-', substr(regexp_replace(datekey, '[^0-9]', ''),5,2), '-01'), 'yyyy-MM-dd')
# MAGIC                      ELSE NULL
# MAGIC                 END,
# MAGIC                 date_clean_guess
# MAGIC             ) AS date_final
# MAGIC         FROM date_parsed
# MAGIC     ),
# MAGIC 
# MAGIC     -- 6) Build final output columns
# MAGIC     cleaned AS (
# MAGIC         SELECT
# MAGIC             datekey AS datekey_raw, date AS raw_date_string, month AS raw_month_string,
# MAGIC             monthno AS raw_monthno_string, yr AS raw_year_string,
# MAGIC             date_final AS date_clean,
# MAGIC             date_format(date_final, 'yyyyMMdd') AS datekey_std,
# MAGIC             date_format(date_final, 'MMM') AS monthname_std,
# MAGIC             cast(month(date_final) AS INT) AS monthnum_std,
# MAGIC             year(date_final) AS year_std
# MAGIC         FROM final_prep
# MAGIC         WHERE date_final IS NOT NULL
# MAGIC     )
# MAGIC 
# MAGIC     SELECT
# MAGIC         date_clean,
# MAGIC         datekey_std,
# MAGIC         monthname_std,
# MAGIC         monthnum_std,
# MAGIC         year_std
# MAGIC     FROM cleaned;

# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# old

# CELL ********************

# MAGIC %%sql
# MAGIC --Drop target table if exists (optional, helpful during development)
# MAGIC DROP TABLE IF EXISTS Silver_LH.Date_Data;
# MAGIC 
# MAGIC --Create cleaned table from Bronze raw data using purely Spark SQL
# MAGIC CREATE TABLE Silver_LH.Date_Data
# MAGIC USING DELTA
# MAGIC AS
# MAGIC WITH raw AS (
# MAGIC   SELECT *
# MAGIC   FROM Bronze_LH.Raw_Date_Data
# MAGIC ),
# MAGIC 
# MAGIC -- 3) normalize textual month numbers like "three" or "Two" -> numeric string
# MAGIC monthno_normalized AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- remove extra spaces
# MAGIC     trim(coalesce(monthno, '')) AS monthno_raw,
# MAGIC     -- map common English words to numbers (case-insensitive)
# MAGIC     CASE
# MAGIC       WHEN lower(trim(monthno)) IN ('one','jan','january','i') THEN '1'
# MAGIC       WHEN lower(trim(monthno)) IN ('two','feb','february','ii') THEN '2'
# MAGIC       WHEN lower(trim(monthno)) IN ('three','mar','march','iii') THEN '3'
# MAGIC       WHEN lower(trim(monthno)) IN ('four','apr','april','iv') THEN '4'
# MAGIC       WHEN lower(trim(monthno)) IN ('five','may','v') THEN '5'
# MAGIC       WHEN lower(trim(monthno)) IN ('six','jun','june','vi') THEN '6'
# MAGIC       WHEN lower(trim(monthno)) IN ('seven','jul','july','vii') THEN '7'
# MAGIC       WHEN lower(trim(monthno)) IN ('eight','aug','august','viii') THEN '8'
# MAGIC       WHEN lower(trim(monthno)) IN ('nine','sep','sept','september','ix') THEN '9'
# MAGIC       WHEN lower(trim(monthno)) IN ('ten','oct','october','x') THEN '10'
# MAGIC       WHEN lower(trim(monthno)) IN ('eleven','nov','november','xi') THEN '11'
# MAGIC       WHEN lower(trim(monthno)) IN ('twelve','dec','december','xii') THEN '12'
# MAGIC       ELSE
# MAGIC         -- if it looks numeric, keep only digits; else NULL
# MAGIC         regexp_replace(trim(monthno), '[^0-9]', '')
# MAGIC     END AS monthno_fixed
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC -- 4) normalize year: if 'yr' looks like 2-digit (e.g. 23) convert to 20xx; else keep digits
# MAGIC year_normalized AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     trim(coalesce(yr, '')) AS yr_raw,
# MAGIC     CASE
# MAGIC       WHEN yr IS NULL OR trim(yr) = '' THEN NULL
# MAGIC       WHEN length(regexp_replace(trim(yr), '[^0-9]', '')) = 2
# MAGIC         THEN concat('20', lpad(regexp_replace(trim(yr), '[^0-9]', ''), 2, '0'))
# MAGIC       WHEN length(regexp_replace(trim(yr), '[^0-9]', '')) = 4
# MAGIC         THEN regexp_replace(trim(yr), '[^0-9]', '')
# MAGIC       ELSE NULL
# MAGIC     END AS year_fixed
# MAGIC   FROM monthno_normalized
# MAGIC ),
# MAGIC 
# MAGIC -- 5) try parsing the free text `date` column using multiple formats
# MAGIC --    order: yyyy-MM-dd, yyyyMMdd, MMMM d yyyy (e.g., March 1 2023), MMM d yyyy (Mar 1 2023),
# MAGIC --           yyyy-MM (use first day of month), fallback using constructed year+monthno if available
# MAGIC date_parsed AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- attempt direct parses (to_date returns null if format doesn't match)
# MAGIC     coalesce(
# MAGIC       to_date(date, 'yyyy-MM-dd'),
# MAGIC       to_date(date, 'yyyyMMdd'),
# MAGIC       to_date(date, 'yyyy-M-d'),
# MAGIC       to_date(date, 'MMMM d yyyy'),  -- e.g., 'March 1 2023'
# MAGIC       to_date(date, 'MMM d yyyy'),   -- e.g., 'Mar 1 2023'
# MAGIC       to_date(date, 'yyyy-MM'),      -- gives first day of month if format matches
# MAGIC       -- fallback: if date column is NULL or unparseable, and we have year_fixed & monthno_fixed,
# MAGIC       -- construct a date as first day of that month (YYYY-MM-01)
# MAGIC       to_date(concat(year_fixed, '-', lpad(monthno_fixed, 2, '0'), '-01'), 'yyyy-MM-dd')
# MAGIC     ) AS date_clean_guess
# MAGIC   FROM year_normalized
# MAGIC ),
# MAGIC 
# MAGIC -- 6) Build final cleaned fields: standardized datekey (yyyyMMdd), month name (MMM), month number, year
# MAGIC final_prep AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- If datekey exists in raw but is messy (like '202303' or '20230101' or '2023-02-01'),
# MAGIC     -- try to normalize it by parsing similarly; else derive from date_clean_guess
# MAGIC     coalesce(
# MAGIC       -- try parse datekey in common formats
# MAGIC       to_date(datekey, 'yyyy-MM-dd'),
# MAGIC       to_date(datekey, 'yyyyMMdd'),
# MAGIC       -- if datekey is yyyymm (6 digits), interpret as first day of that month
# MAGIC       CASE WHEN regexp_replace(coalesce(datekey, ''), '[^0-9]', '') RLIKE '^\\d{6}$'
# MAGIC            THEN to_date(concat(substr(regexp_replace(datekey, '[^0-9]', ''),1,4), '-', substr(regexp_replace(datekey, '[^0-9]', ''),5,2), '-01'), 'yyyy-MM-dd')
# MAGIC            ELSE NULL
# MAGIC       END,
# MAGIC       -- fallback: use parsed date column
# MAGIC       date_clean_guess
# MAGIC     ) AS date_final
# MAGIC   FROM date_parsed
# MAGIC ),
# MAGIC 
# MAGIC -- 7) remove bad rows and deduplicate
# MAGIC cleaned AS (
# MAGIC   SELECT
# MAGIC     -- keep original columns you want preserved (datekey original retained) plus computed fields
# MAGIC     datekey AS datekey_raw,
# MAGIC     date AS raw_date_string,
# MAGIC     month AS raw_month_string,
# MAGIC     monthno AS raw_monthno_string,
# MAGIC     yr AS raw_year_string,
# MAGIC 
# MAGIC     date_final AS date_clean,
# MAGIC 
# MAGIC     -- standardized datekey as yyyyMMdd (string) based on date_clean
# MAGIC     date_format(date_final, 'yyyyMMdd') AS datekey_std,
# MAGIC 
# MAGIC     -- canonical month short name (Jan, Feb, ...)
# MAGIC     date_format(date_final, 'MMM') AS monthname_std,
# MAGIC 
# MAGIC     -- month number as integer
# MAGIC     cast(month(date_final) AS INT) AS monthnum_std,
# MAGIC 
# MAGIC     -- canonical 4-digit year
# MAGIC     year(date_final) AS year_std
# MAGIC 
# MAGIC   FROM final_prep
# MAGIC   -- remove rows where we couldn't produce a valid date
# MAGIC   WHERE date_final IS NOT NULL
# MAGIC ),
# MAGIC 
# MAGIC -- 8) final dedup: prefer rows by datekey_raw then distinct by date_clean
# MAGIC deduped AS (
# MAGIC   SELECT
# MAGIC     datekey_raw,
# MAGIC     raw_date_string,
# MAGIC     raw_month_string,
# MAGIC     raw_monthno_string,
# MAGIC     raw_year_string,
# MAGIC     date_clean,
# MAGIC     datekey_std,
# MAGIC     monthname_std,
# MAGIC     monthnum_std,
# MAGIC     year_std
# MAGIC   FROM (
# MAGIC     SELECT *,
# MAGIC       row_number() OVER (PARTITION BY date_clean ORDER BY coalesce(datekey_raw, '') DESC) AS rn
# MAGIC     FROM cleaned
# MAGIC   ) t
# MAGIC   WHERE rn = 1
# MAGIC )
# MAGIC 
# MAGIC -- 9) select into the table
# MAGIC SELECT
# MAGIC   date_clean,
# MAGIC   datekey_std,
# MAGIC   monthname_std,
# MAGIC   monthnum_std,
# MAGIC   year_std
# MAGIC FROM deduped;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# Product Data

# CELL ********************

# MAGIC %%sql
# MAGIC -- DROP target (optional)
# MAGIC DROP TABLE IF EXISTS Silver_LH.Product_Data;
# MAGIC 
# MAGIC -- CREATE cleaned table using Spark SQL only
# MAGIC CREATE TABLE Silver_LH.Product_Data
# MAGIC USING DELTA
# MAGIC AS
# MAGIC 
# MAGIC WITH raw AS (
# MAGIC   SELECT *
# MAGIC   FROM Bronze_LH.Raw_Product_Data
# MAGIC ),
# MAGIC 
# MAGIC /* 1) Normalize product_id digits */
# MAGIC id_normalized AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     regexp_replace(product_id, '[^0-9]', '') AS id_digits
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC id_std AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN id_digits = '' THEN NULL
# MAGIC       ELSE concat('P', lpad(id_digits, 3, '0'))
# MAGIC     END AS product_id_std
# MAGIC   FROM id_normalized
# MAGIC ),
# MAGIC 
# MAGIC /* 2) Clean & normalize text columns
# MAGIC    Note: use backticks for column names with spaces like `Product Name` and `cost price`
# MAGIC */
# MAGIC text_std AS (
# MAGIC   SELECT
# MAGIC     product_id_std,
# MAGIC     -- original normalized candidate (title-case)
# MAGIC     initcap(trim(`Product Name`)) AS product_name_std,
# MAGIC     -- canonicalize category variants
# MAGIC     CASE
# MAGIC       WHEN lower(trim(category)) IN ('electronics','electronic','electrnics') THEN 'Electronics'
# MAGIC       WHEN lower(trim(category)) IN ('furniture','furnture') THEN 'Furniture'
# MAGIC       WHEN lower(trim(category)) IN ('clothing','clothng','cloths') THEN 'Clothing'
# MAGIC       WHEN lower(trim(category)) IN ('home appliance','homeappliance','home appliance') THEN 'Home Appliance'
# MAGIC       ELSE initcap(lower(trim(category)))
# MAGIC     END AS category_std,
# MAGIC     initcap(trim(SubCategory)) AS subcategory_std,
# MAGIC     trim(coalesce(`cost price`, '')) AS cost_price_raw,
# MAGIC     trim(coalesce(sellingPrice, '')) AS selling_price_raw
# MAGIC   FROM id_std
# MAGIC ),
# MAGIC 
# MAGIC /* 2b) Canonicalize product_name variants to a standard name
# MAGIC    Replace hyphens/underscores, collapse spaces and check lower-cased pattern.
# MAGIC */
# MAGIC product_canonical AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- normalize to lowercase and replace - and _ with space, collapse multiple spaces
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         lower(regexp_replace(product_name_std, '[-_]+', ' ')),
# MAGIC       '\\s+', ' '),
# MAGIC     '^\\s+|\\s+$', '') AS product_norm
# MAGIC   FROM text_std
# MAGIC ),
# MAGIC 
# MAGIC product_mapped AS (
# MAGIC   SELECT
# MAGIC     product_id_std,
# MAGIC     product_name_std,
# MAGIC     category_std,
# MAGIC     subcategory_std,
# MAGIC     cost_price_raw,
# MAGIC     selling_price_raw,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN product_norm RLIKE '.*samsung.*tv.*55.*' THEN 'Samsung Tv 55'
# MAGIC       WHEN product_norm RLIKE '.*samsung.*tv55.*' THEN 'Samsung Tv 55'
# MAGIC       WHEN product_norm RLIKE '.*t\\s*shirt.*' OR product_norm RLIKE '.*t-shirt.*' THEN 'T Shirt'
# MAGIC       WHEN product_norm RLIKE '.*dinig.*table.*' THEN 'Dining Table'
# MAGIC       WHEN product_norm RLIKE '.*dining.*table.*' THEN 'Dining Table'
# MAGIC       WHEN product_norm RLIKE '.*dell.*laptop.*' THEN 'Dell Laptop'
# MAGIC       WHEN product_norm RLIKE '.*microwave.*oven.*' THEN 'Microwave Oven'
# MAGIC       WHEN product_norm RLIKE '.*blender.*' THEN 'Blender'
# MAGIC       ELSE product_name_std
# MAGIC     END AS product_name_canonical
# MAGIC   FROM product_canonical
# MAGIC ),
# MAGIC 
# MAGIC /* 3) Normalize words like 'sixty' -> '60' to help parse 'sixty thousand' */
# MAGIC price_normalized AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     lower(cost_price_raw) AS cp1,
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         regexp_replace(
# MAGIC           regexp_replace(cp1, 'sixty', '60'),
# MAGIC         'fifty', '50'),
# MAGIC       'forty', '40'),
# MAGIC     'thirty', '30') AS cp2,
# MAGIC 
# MAGIC     lower(selling_price_raw) AS sp1,
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         regexp_replace(
# MAGIC           regexp_replace(sp1, 'sixty', '60'),
# MAGIC         'fifty', '50'),
# MAGIC       'forty', '40'),
# MAGIC     'thirty', '30') AS sp2
# MAGIC 
# MAGIC   FROM product_mapped
# MAGIC ),
# MAGIC 
# MAGIC /* 4) Convert textual prices to numeric INT values */
# MAGIC price_cleaned AS (
# MAGIC   SELECT
# MAGIC     product_id_std,
# MAGIC     product_name_canonical AS product_name_std,
# MAGIC     category_std,
# MAGIC     subcategory_std,
# MAGIC     cost_price_raw,
# MAGIC     selling_price_raw,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN cp2 IS NULL OR trim(cp2) = '' THEN NULL
# MAGIC       WHEN trim(cp2) IN ('n/a','na','-') THEN NULL
# MAGIC       ELSE
# MAGIC         CASE
# MAGIC           WHEN instr(cp2, ' thousand') > 0 THEN
# MAGIC             CAST(regexp_replace(regexp_replace(cp2, '\\s+thousand', '000'), '[^0-9]', '') AS INT)
# MAGIC           WHEN cp2 RLIKE '^[0-9]+k$' THEN
# MAGIC             CAST(regexp_replace(cp2, 'k$', '000') AS INT)
# MAGIC           WHEN cp2 RLIKE '[0-9]' THEN
# MAGIC             CAST(regexp_replace(cp2, '[^0-9]', '') AS INT)
# MAGIC           ELSE NULL
# MAGIC         END
# MAGIC     END AS cost_price_clean,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN sp2 IS NULL OR trim(sp2) = '' THEN NULL
# MAGIC       WHEN trim(sp2) IN ('n/a','na','-') THEN NULL
# MAGIC       ELSE
# MAGIC         CASE
# MAGIC           WHEN instr(sp2, ' thousand') > 0 THEN
# MAGIC             CAST(regexp_replace(regexp_replace(sp2, '\\s+thousand', '000'), '[^0-9]', '') AS INT)
# MAGIC           WHEN sp2 RLIKE '^[0-9]+k$' THEN
# MAGIC             CAST(regexp_replace(sp2, 'k$', '000') AS INT)
# MAGIC           WHEN sp2 RLIKE '[0-9]' THEN
# MAGIC             CAST(regexp_replace(sp2, '[^0-9]', '') AS INT)
# MAGIC           ELSE NULL
# MAGIC         END
# MAGIC     END AS selling_price_clean
# MAGIC 
# MAGIC   FROM price_normalized
# MAGIC ),
# MAGIC 
# MAGIC /* 5) Deduplicate: prefer rows with selling price, then cost price */
# MAGIC ranked AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     ROW_NUMBER() OVER (
# MAGIC       PARTITION BY product_id_std
# MAGIC       ORDER BY
# MAGIC         CASE WHEN selling_price_clean IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         CASE WHEN cost_price_clean IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         product_name_std ASC
# MAGIC     ) AS rn
# MAGIC   FROM price_cleaned
# MAGIC )
# MAGIC 
# MAGIC SELECT
# MAGIC   product_id_std AS product_id,
# MAGIC   product_name_std AS product_name,
# MAGIC   category_std AS category,
# MAGIC   subcategory_std AS subcategory,
# MAGIC   cost_price_clean AS cost_price,
# MAGIC   selling_price_clean AS selling_price
# MAGIC FROM ranked
# MAGIC WHERE rn = 1
# MAGIC   AND product_id_std IS NOT NULL
# MAGIC ;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# old


# CELL ********************

# MAGIC %%sql
# MAGIC -- DROP target (optional)
# MAGIC DROP TABLE IF EXISTS Silver_LH.Product_Data;
# MAGIC 
# MAGIC -- CREATE cleaned table using Spark SQL only
# MAGIC CREATE TABLE Silver_LH.Product_Data
# MAGIC USING DELTA
# MAGIC AS
# MAGIC 
# MAGIC WITH raw AS (
# MAGIC   SELECT *
# MAGIC   FROM Bronze_LH.Raw_Product_Data
# MAGIC ),
# MAGIC 
# MAGIC /* 1) Normalize product_id digits */
# MAGIC id_normalized AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     regexp_replace(product_id, '[^0-9]', '') AS id_digits
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC id_std AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN id_digits = '' THEN NULL
# MAGIC       ELSE concat('P', lpad(id_digits, 3, '0'))
# MAGIC     END AS product_id_std
# MAGIC   FROM id_normalized
# MAGIC ),
# MAGIC 
# MAGIC /* 2) Clean & normalize text columns
# MAGIC    Note: use backticks for column names with spaces like `Product Name` and `cost price`
# MAGIC */
# MAGIC text_std AS (
# MAGIC   SELECT
# MAGIC     product_id_std,
# MAGIC     -- Title case product name and trim. Use `Product Name` (exact column name from your source).
# MAGIC     initcap(trim(`Product Name`)) AS product_name_std,
# MAGIC     -- canonicalize category variants
# MAGIC     CASE
# MAGIC       WHEN lower(trim(category)) IN ('electronics','electronic','electrnics') THEN 'Electronics'
# MAGIC       WHEN lower(trim(category)) IN ('furniture','furnture') THEN 'Furniture'
# MAGIC       WHEN lower(trim(category)) IN ('clothing','clothng','cloths') THEN 'Clothing'
# MAGIC       WHEN lower(trim(category)) IN ('home appliance','homeappliance','home appliance') THEN 'Home Appliance'
# MAGIC       ELSE initcap(lower(trim(category)))
# MAGIC     END AS category_std,
# MAGIC     -- SubCategory column appears as 'SubCategory' (no spaces)
# MAGIC     initcap(trim(SubCategory)) AS subcategory_std,
# MAGIC     -- keep raw price strings (use backticks for `cost price`)
# MAGIC     trim(coalesce(`cost price`, '')) AS cost_price_raw,
# MAGIC     trim(coalesce(sellingPrice, '')) AS selling_price_raw
# MAGIC   FROM id_std
# MAGIC ),
# MAGIC 
# MAGIC /* 3) Normalize words like 'sixty' -> '60' to help parse 'sixty thousand' */
# MAGIC price_normalized AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     lower(cost_price_raw) AS cp1,
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         regexp_replace(
# MAGIC           regexp_replace(cp1, 'sixty', '60'),
# MAGIC         'fifty', '50'),
# MAGIC       'forty', '40'),
# MAGIC     'thirty', '30') AS cp2,
# MAGIC 
# MAGIC     lower(selling_price_raw) AS sp1,
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         regexp_replace(
# MAGIC           regexp_replace(sp1, 'sixty', '60'),
# MAGIC         'fifty', '50'),
# MAGIC       'forty', '40'),
# MAGIC     'thirty', '30') AS sp2
# MAGIC 
# MAGIC   FROM text_std
# MAGIC ),
# MAGIC 
# MAGIC /* 4) Convert textual prices to numeric INT values */
# MAGIC price_cleaned AS (
# MAGIC   SELECT
# MAGIC     product_id_std,
# MAGIC     product_name_std,
# MAGIC     category_std,
# MAGIC     subcategory_std,
# MAGIC     cost_price_raw,
# MAGIC     selling_price_raw,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN cp2 IS NULL OR trim(cp2) = '' THEN NULL
# MAGIC       WHEN trim(cp2) IN ('n/a','na','-') THEN NULL
# MAGIC       ELSE
# MAGIC         CASE
# MAGIC           -- "60 thousand" -> replace ' thousand' with '000' then strip nondigits
# MAGIC           WHEN instr(cp2, ' thousand') > 0 THEN
# MAGIC             CAST(regexp_replace(regexp_replace(cp2, '\\s+thousand', '000'), '[^0-9]', '') AS INT)
# MAGIC           -- trailing k e.g., 40k
# MAGIC           WHEN cp2 RLIKE '^[0-9]+k$' THEN
# MAGIC             CAST(regexp_replace(cp2, 'k$', '000') AS INT)
# MAGIC           WHEN cp2 RLIKE '[0-9]' THEN
# MAGIC             CAST(regexp_replace(cp2, '[^0-9]', '') AS INT)
# MAGIC           ELSE NULL
# MAGIC         END
# MAGIC     END AS cost_price_clean,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN sp2 IS NULL OR trim(sp2) = '' THEN NULL
# MAGIC       WHEN trim(sp2) IN ('n/a','na','-') THEN NULL
# MAGIC       ELSE
# MAGIC         CASE
# MAGIC           WHEN instr(sp2, ' thousand') > 0 THEN
# MAGIC             CAST(regexp_replace(regexp_replace(sp2, '\\s+thousand', '000'), '[^0-9]', '') AS INT)
# MAGIC           WHEN sp2 RLIKE '^[0-9]+k$' THEN
# MAGIC             CAST(regexp_replace(sp2, 'k$', '000') AS INT)
# MAGIC           WHEN sp2 RLIKE '[0-9]' THEN
# MAGIC             CAST(regexp_replace(sp2, '[^0-9]', '') AS INT)
# MAGIC           ELSE NULL
# MAGIC         END
# MAGIC     END AS selling_price_clean
# MAGIC 
# MAGIC   FROM price_normalized
# MAGIC ),
# MAGIC 
# MAGIC /* 5) Deduplicate: prefer rows with selling price, then cost price */
# MAGIC ranked AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     ROW_NUMBER() OVER (
# MAGIC       PARTITION BY product_id_std
# MAGIC       ORDER BY
# MAGIC         CASE WHEN selling_price_clean IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         CASE WHEN cost_price_clean IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         product_name_std ASC
# MAGIC     ) AS rn
# MAGIC   FROM price_cleaned
# MAGIC )
# MAGIC 
# MAGIC SELECT
# MAGIC   product_id_std AS product_id,
# MAGIC   product_name_std AS product_name,
# MAGIC   category_std AS category,
# MAGIC   subcategory_std AS subcategory,
# MAGIC   cost_price_clean AS cost_price,
# MAGIC   selling_price_clean AS selling_price
# MAGIC FROM ranked
# MAGIC WHERE rn = 1
# MAGIC   AND product_id_std IS NOT NULL
# MAGIC ;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# Sales_Transactions

# CELL ********************

# MAGIC %%sql
# MAGIC -- DROP target if you want to re-create (optional)
# MAGIC DROP TABLE IF EXISTS Silver_LH.Sales_Transactions;
# MAGIC 
# MAGIC -- Create cleaned table using Spark SQL only
# MAGIC CREATE TABLE Silver_LH.Sales_Transactions
# MAGIC USING DELTA
# MAGIC AS
# MAGIC 
# MAGIC WITH raw AS (
# MAGIC   SELECT * FROM Bronze_LH.Raw_Sales_Transactions
# MAGIC ),
# MAGIC 
# MAGIC /* 1) Normalize quantity words to digits (a small set). Keep a simple chain of replacements. */
# MAGIC qty_norm AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     lower(trim(quantity)) AS quantity_raw,
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         regexp_replace(
# MAGIC           regexp_replace(lower(trim(quantity)),
# MAGIC             'fifteen', '15'),
# MAGIC           'fourteen','14'),
# MAGIC         'eight','8'),
# MAGIC       'two','2') AS qty_step
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC qty_clean AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN qty_step RLIKE '^[0-9]+$' THEN CAST(regexp_replace(qty_step,'[^0-9]','') AS INT)
# MAGIC       WHEN qty_step RLIKE '^[0-9]+\\.[0-9]+$' THEN CAST(FLOOR(CAST(regexp_replace(qty_step,'[^0-9.]','') AS DOUBLE)) AS INT)
# MAGIC       ELSE NULL
# MAGIC     END AS quantity_clean
# MAGIC   FROM qty_norm
# MAGIC ),
# MAGIC 
# MAGIC /* 2) Basic text normalization for product and store, keep raw price strings */
# MAGIC -- We'll compute normalized tokens and then map to canonical values
# MAGIC text_norm AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- normalize product/store text (lower, replace hyphen/underscore with space, collapse spaces)
# MAGIC     regexp_replace(regexp_replace(lower(regexp_replace(product,'[-_]+',' ')),'\\s+',' '),'^\\s+|\\s+$','') AS product_norm,
# MAGIC     regexp_replace(regexp_replace(lower(regexp_replace(store,'[-_]+',' ')),'\\s+',' '),'^\\s+|\\s+$','') AS store_norm,
# MAGIC     initcap(trim(product))    AS product_std_orig,
# MAGIC     initcap(trim(store))      AS store_std_orig,
# MAGIC     trim(date)                AS date_raw,
# MAGIC     trim(revenue)             AS revenue_raw,
# MAGIC     trim(cost)                AS cost_raw,
# MAGIC     trim(profit)              AS profit_raw
# MAGIC   FROM qty_clean
# MAGIC ),
# MAGIC 
# MAGIC /* 3) map normalized strings to canonical product and store names (same rules as product table) */
# MAGIC mapped_names AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN product_norm RLIKE '.*samsung.*tv.*55.*' THEN 'Samsung Tv 55'
# MAGIC       WHEN product_norm RLIKE '.*samsung.*tv55.*' THEN 'Samsung Tv 55'
# MAGIC       WHEN product_norm RLIKE '.*t\\s*shirt.*' THEN 'T Shirt'
# MAGIC       WHEN product_norm RLIKE '.*t-shirt.*' THEN 'T Shirt'
# MAGIC       WHEN product_norm RLIKE '.*dinig.*table.*' THEN 'Dining Table'
# MAGIC       WHEN product_norm RLIKE '.*dining.*table.*' THEN 'Dining Table'
# MAGIC       WHEN product_norm RLIKE '.*dell.*laptop.*' THEN 'Dell Laptop'
# MAGIC       WHEN product_norm RLIKE '.*microwave.*oven.*' THEN 'Microwave Oven'
# MAGIC       WHEN product_norm RLIKE '.*blender.*' THEN 'Blender'
# MAGIC       ELSE product_std_orig
# MAGIC     END AS product_canonical,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN store_norm RLIKE '.*retailx.*bangalor.*' THEN 'Retailx-bangalore'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*bangalore.*' THEN 'Retailx-bangalore'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*bangaluru.*' THEN 'Retailx-bangalore'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*mumbai.*' THEN 'Retailx-mumbai'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*kolkatt.*' THEN 'Retailx-kolkata'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*delhi.*' THEN 'Retailx-delhi'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*hydra.*' THEN 'Retailx-hyderabad'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*chennai.*' THEN 'Retailx-chennai'
# MAGIC       ELSE store_std_orig
# MAGIC     END AS store_canonical
# MAGIC 
# MAGIC   FROM text_norm
# MAGIC ),
# MAGIC 
# MAGIC /* 4) Normalize a few common word-numbers in revenue/cost/profit strings to simplify parsing */
# MAGIC price_words AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     regexp_replace(lower(revenue_raw), 'sixty', '60')  AS revenue_step,
# MAGIC     regexp_replace(lower(cost_raw),    'sixteen', '16') AS cost_step,
# MAGIC     regexp_replace(lower(profit_raw),  'sixteen', '16') AS profit_step
# MAGIC   FROM mapped_names
# MAGIC ),
# MAGIC 
# MAGIC /* 5) Parse monetary strings into numeric BIGINT values.
# MAGIC      - Handles: 'k' (thousand), 'l' or 'L' (lakh, *100000), 'thousand' word, commas, currency symbols.
# MAGIC */
# MAGIC price_parsed AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN revenue_step IS NULL OR trim(revenue_step) = '' THEN NULL
# MAGIC       WHEN revenue_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[lL]' OR revenue_step RLIKE 'lakh' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(revenue_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 100000) AS BIGINT)
# MAGIC       WHEN revenue_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[kK]' OR revenue_step RLIKE 'thousand' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(revenue_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 1000) AS BIGINT)
# MAGIC       WHEN revenue_step RLIKE '[0-9]' THEN CAST(regexp_replace(revenue_step, '[^0-9]', '') AS BIGINT)
# MAGIC       ELSE NULL
# MAGIC     END AS revenue_clean,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN cost_step IS NULL OR trim(cost_step) = '' THEN NULL
# MAGIC       WHEN cost_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[lL]' OR cost_step RLIKE 'lakh' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(cost_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 100000) AS BIGINT)
# MAGIC       WHEN cost_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[kK]' OR cost_step RLIKE 'thousand' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(cost_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 1000) AS BIGINT)
# MAGIC       WHEN cost_step RLIKE '[0-9]' THEN CAST(regexp_replace(cost_step, '[^0-9]', '') AS BIGINT)
# MAGIC       ELSE NULL
# MAGIC     END AS cost_clean,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN profit_step IS NULL OR trim(profit_step) = '' THEN NULL
# MAGIC       WHEN profit_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[lL]' OR profit_step RLIKE 'lakh' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(profit_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 100000) AS BIGINT)
# MAGIC       WHEN profit_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[kK]' OR profit_step RLIKE 'thousand' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(profit_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 1000) AS BIGINT)
# MAGIC       WHEN profit_step RLIKE '[0-9]' THEN CAST(regexp_replace(profit_step, '[^0-9]', '') AS BIGINT)
# MAGIC       ELSE NULL
# MAGIC     END AS profit_clean
# MAGIC 
# MAGIC   FROM price_words
# MAGIC ),
# MAGIC 
# MAGIC /* 6) Parse date using common formats and fallback to first 10 chars */
# MAGIC date_parsed AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     coalesce(
# MAGIC       to_date(date_raw, 'yyyy-MM-dd'),
# MAGIC       to_date(date_raw, 'yyyy/MM/dd'),
# MAGIC       to_date(date_raw, 'dd-MM-yyyy'),
# MAGIC       to_date(date_raw, 'dd/MM/yyyy'),
# MAGIC       to_date(substr(date_raw,1,10), 'yyyy-MM-dd')
# MAGIC     ) AS date_clean
# MAGIC   FROM price_parsed
# MAGIC ),
# MAGIC 
# MAGIC /* 7) Final selection: keep rows that have a parsed date and sale_id */
# MAGIC final_clean AS (
# MAGIC   SELECT
# MAGIC     CAST(sale_id AS INT) AS sale_id,
# MAGIC     product_canonical    AS product,
# MAGIC     store_canonical      AS store,
# MAGIC     date_clean,
# MAGIC     quantity_clean     AS quantity,
# MAGIC     revenue_clean      AS revenue,
# MAGIC     cost_clean         AS cost,
# MAGIC     profit_clean       AS profit,
# MAGIC     revenue_raw, cost_raw, profit_raw, quantity_raw
# MAGIC   FROM date_parsed
# MAGIC   WHERE date_clean IS NOT NULL
# MAGIC     AND sale_id IS NOT NULL
# MAGIC )
# MAGIC 
# MAGIC SELECT
# MAGIC   sale_id,
# MAGIC   product  AS product,
# MAGIC   store    AS store,
# MAGIC   date_clean   AS date,
# MAGIC   quantity,
# MAGIC   revenue,
# MAGIC   cost,
# MAGIC   profit
# MAGIC FROM final_clean;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# old code

# CELL ********************

# MAGIC %%sql
# MAGIC -- DROP target if you want to re-create (optional)
# MAGIC DROP TABLE IF EXISTS Silver_LH.Sales_Transactions;
# MAGIC 
# MAGIC -- Create cleaned table using Spark SQL only
# MAGIC CREATE TABLE Silver_LH.Sales_Transactions
# MAGIC USING DELTA
# MAGIC AS
# MAGIC 
# MAGIC WITH raw AS (
# MAGIC   SELECT * FROM Bronze_LH.Raw_Sales_Transactions
# MAGIC ),
# MAGIC 
# MAGIC /* 1) Normalize quantity words to digits (a small set). Keep a simple chain of replacements. */
# MAGIC qty_norm AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     lower(trim(quantity)) AS quantity_raw,
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         regexp_replace(
# MAGIC           regexp_replace(lower(trim(quantity)),
# MAGIC             'fifteen', '15'),
# MAGIC           'fourteen','14'),
# MAGIC         'eight','8'),
# MAGIC       'two','2') AS qty_step
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC qty_clean AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN qty_step RLIKE '^[0-9]+$' THEN CAST(regexp_replace(qty_step,'[^0-9]','') AS INT)
# MAGIC       WHEN qty_step RLIKE '^[0-9]+\\.[0-9]+$' THEN CAST(FLOOR(CAST(regexp_replace(qty_step,'[^0-9.]','') AS DOUBLE)) AS INT)
# MAGIC       ELSE NULL
# MAGIC     END AS quantity_clean
# MAGIC   FROM qty_norm
# MAGIC ),
# MAGIC 
# MAGIC /* 2) Basic text normalization for product and store, keep raw price strings */
# MAGIC text_norm AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     initcap(trim(product))    AS product_std,
# MAGIC     initcap(trim(store))      AS store_std,
# MAGIC     trim(date)                AS date_raw,
# MAGIC     trim(revenue)             AS revenue_raw,
# MAGIC     trim(cost)                AS cost_raw,
# MAGIC     trim(profit)              AS profit_raw
# MAGIC   FROM qty_clean
# MAGIC ),
# MAGIC 
# MAGIC /* 3) Normalize a few common word-numbers in revenue/cost/profit strings to simplify parsing */
# MAGIC price_words AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     regexp_replace(lower(revenue_raw), 'sixty', '60')  AS revenue_step,
# MAGIC     regexp_replace(lower(cost_raw),    'sixteen', '16') AS cost_step,
# MAGIC     regexp_replace(lower(profit_raw),  'sixteen', '16') AS profit_step
# MAGIC   FROM text_norm
# MAGIC ),
# MAGIC 
# MAGIC /* 4) Parse monetary strings into numeric BIGINT values.
# MAGIC      - Handles: 'k' (thousand), 'l' or 'L' (lakh, *100000), 'thousand' word, commas, currency symbols.
# MAGIC      - Strategy: extract first numeric (possibly decimal) then apply multiplier per unit.
# MAGIC */
# MAGIC price_parsed AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- revenue
# MAGIC     CASE
# MAGIC       WHEN revenue_step IS NULL OR trim(revenue_step) = '' THEN NULL
# MAGIC       WHEN revenue_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[lL]' OR revenue_step RLIKE 'lakh' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(revenue_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 100000) AS BIGINT)
# MAGIC       WHEN revenue_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[kK]' OR revenue_step RLIKE 'thousand' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(revenue_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 1000) AS BIGINT)
# MAGIC       WHEN revenue_step RLIKE '[0-9]' THEN CAST(regexp_replace(revenue_step, '[^0-9]', '') AS BIGINT)
# MAGIC       ELSE NULL
# MAGIC     END AS revenue_clean,
# MAGIC 
# MAGIC     -- cost (same rules)
# MAGIC     CASE
# MAGIC       WHEN cost_step IS NULL OR trim(cost_step) = '' THEN NULL
# MAGIC       WHEN cost_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[lL]' OR cost_step RLIKE 'lakh' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(cost_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 100000) AS BIGINT)
# MAGIC       WHEN cost_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[kK]' OR cost_step RLIKE 'thousand' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(cost_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 1000) AS BIGINT)
# MAGIC       WHEN cost_step RLIKE '[0-9]' THEN CAST(regexp_replace(cost_step, '[^0-9]', '') AS BIGINT)
# MAGIC       ELSE NULL
# MAGIC     END AS cost_clean,
# MAGIC 
# MAGIC     -- profit (same rules)
# MAGIC     CASE
# MAGIC       WHEN profit_step IS NULL OR trim(profit_step) = '' THEN NULL
# MAGIC       WHEN profit_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[lL]' OR profit_step RLIKE 'lakh' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(profit_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 100000) AS BIGINT)
# MAGIC       WHEN profit_step RLIKE '[0-9]+(\\.[0-9]+)?\\s*[kK]' OR profit_step RLIKE 'thousand' THEN
# MAGIC         CAST((CAST(regexp_replace(regexp_extract(profit_step, '([0-9]+(\\.[0-9]+)?)'), '[^0-9.]','') AS DOUBLE) * 1000) AS BIGINT)
# MAGIC       WHEN profit_step RLIKE '[0-9]' THEN CAST(regexp_replace(profit_step, '[^0-9]', '') AS BIGINT)
# MAGIC       ELSE NULL
# MAGIC     END AS profit_clean
# MAGIC 
# MAGIC   FROM price_words
# MAGIC ),
# MAGIC 
# MAGIC /* 5) Parse date using common formats and fallback to first 10 chars */
# MAGIC date_parsed AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     coalesce(
# MAGIC       to_date(date_raw, 'yyyy-MM-dd'),
# MAGIC       to_date(date_raw, 'yyyy/MM/dd'),
# MAGIC       to_date(date_raw, 'dd-MM-yyyy'),
# MAGIC       to_date(date_raw, 'dd/MM/yyyy'),
# MAGIC       to_date(substr(date_raw,1,10), 'yyyy-MM-dd')
# MAGIC     ) AS date_clean
# MAGIC   FROM price_parsed
# MAGIC ),
# MAGIC 
# MAGIC /* 6) Final selection: keep rows that have a parsed date and sale_id (optionally cast sale_id to int) */
# MAGIC final_clean AS (
# MAGIC   SELECT
# MAGIC     CAST(sale_id AS INT) AS sale_id,
# MAGIC     product_std,
# MAGIC     store_std,
# MAGIC     date_clean,
# MAGIC     quantity_clean     AS quantity,
# MAGIC     revenue_clean      AS revenue,
# MAGIC     cost_clean         AS cost,
# MAGIC     profit_clean       AS profit,
# MAGIC     revenue_raw, cost_raw, profit_raw, quantity_raw
# MAGIC   FROM date_parsed
# MAGIC   WHERE date_clean IS NOT NULL
# MAGIC     AND sale_id IS NOT NULL
# MAGIC )
# MAGIC 
# MAGIC SELECT
# MAGIC   sale_id,
# MAGIC   product_std  AS product,
# MAGIC   store_std    AS store,
# MAGIC   date_clean   AS date,
# MAGIC   quantity,
# MAGIC   revenue,
# MAGIC   cost,
# MAGIC   profit
# MAGIC FROM final_clean;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# STORE DATA

# CELL ********************

# MAGIC %%sql
# MAGIC -- DROP + CREATE cleaned store table (Spark SQL)
# MAGIC DROP TABLE IF EXISTS Silver_LH.Store_Data;
# MAGIC 
# MAGIC CREATE TABLE Silver_LH.Store_Data
# MAGIC USING DELTA
# MAGIC AS
# MAGIC 
# MAGIC WITH raw AS (
# MAGIC   SELECT * FROM Bronze_LH.Raw_Store_Data
# MAGIC ),
# MAGIC 
# MAGIC /* 1) canonicalize and cast store id (note backticks for column name with space) */
# MAGIC id_cast AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN trim(`store id`) RLIKE '^[0-9]+$' THEN CAST(trim(`store id`) AS INT)
# MAGIC       ELSE NULL
# MAGIC     END AS store_id_int
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC /* 2) normalize text columns: create normalized tokens for mapping */
# MAGIC text_norm AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     -- create a normalized lower-case token for store name: replace - and _ with space, collapse spaces, trim
# MAGIC     regexp_replace(
# MAGIC       regexp_replace(
# MAGIC         lower(regexp_replace(coalesce(`Store Name`, ''), '[-_]+', ' ')),
# MAGIC       '\\s+', ' '),
# MAGIC     '^\\s+|\\s+$', '') AS store_norm,
# MAGIC 
# MAGIC     initcap(trim(`Store Name`)) AS store_name_std,
# MAGIC     initcap(trim(city))        AS city_std,
# MAGIC     initcap(trim(manager))     AS manager_std,
# MAGIC     lower(trim(Region))        AS region_raw,
# MAGIC     trim(Phone)                AS phone_raw
# MAGIC   FROM id_cast
# MAGIC ),
# MAGIC 
# MAGIC /* 3) map normalized token to canonical store name and canonicalize city/region */
# MAGIC store_mapped AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN store_norm RLIKE '.*retailx.*bangalor.*' THEN 'Retailx-bangalore'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*bangalore.*' THEN 'Retailx-bangalore'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*bangaluru.*' THEN 'Retailx-bangalore'
# MAGIC 
# MAGIC       WHEN store_norm RLIKE '.*retailx.*mumbai.*' THEN 'Retailx-mumbai'
# MAGIC 
# MAGIC       WHEN store_norm RLIKE '.*retailx.*kolkatt.*' THEN 'Retailx-kolkata'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*kolkata.*' THEN 'Retailx-kolkata'
# MAGIC 
# MAGIC       WHEN store_norm RLIKE '.*retailx.*delhi.*'  THEN 'Retailx-delhi'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*hydra.*'  THEN 'Retailx-hyderabad'
# MAGIC       WHEN store_norm RLIKE '.*retailx.*chennai.*' THEN 'Retailx-chennai'
# MAGIC 
# MAGIC       -- fallback: keep title-cased original cleaned name
# MAGIC       ELSE initcap(trim(coalesce(`Store Name`, '')))
# MAGIC     END AS store_name_canonical,
# MAGIC 
# MAGIC     initcap(trim(coalesce(city,''))) AS city_clean,
# MAGIC 
# MAGIC     CASE
# MAGIC       WHEN region_raw IN ('south','s') THEN 'South'
# MAGIC       WHEN region_raw IN ('north','n') THEN 'North'
# MAGIC       WHEN region_raw IN ('east','e') THEN 'East'
# MAGIC       WHEN region_raw IN ('west','w') THEN 'West'
# MAGIC       WHEN region_raw IN ('south ','southindia','south india','s-o-u-t-h') THEN 'South'
# MAGIC       WHEN region_raw IN ('south west','southwest') THEN 'South-West'
# MAGIC       WHEN region_raw IN ('north east','northeast') THEN 'North-East'
# MAGIC       WHEN region_raw IS NULL OR trim(region_raw) = '' THEN 'Unknown'
# MAGIC       ELSE initcap(region_raw)
# MAGIC     END AS region_clean,
# MAGIC 
# MAGIC     phone_raw
# MAGIC   FROM text_norm
# MAGIC ),
# MAGIC 
# MAGIC /* 4) normalize phone: remove non-digits; keep only 10-digit numbers; else NULL */
# MAGIC phone_clean AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     regexp_replace(coalesce(phone_raw,''), '[^0-9]', '') AS phone_digits,
# MAGIC     CASE
# MAGIC       WHEN length(regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')) = 10
# MAGIC         THEN regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')
# MAGIC       WHEN length(regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')) = 11
# MAGIC            AND regexp_replace(coalesce(phone_raw,''), '[^0-9]', '') RLIKE '^(0|91)[0-9]{9}$'
# MAGIC         THEN substr(regexp_replace(coalesce(phone_raw,''), '[^0-9]', ''), -10, 10)
# MAGIC       WHEN length(regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')) > 11
# MAGIC            AND regexp_replace(coalesce(phone_raw,''), '[^0-9]', '') RLIKE '.*[0-9]{10}$'
# MAGIC         THEN regexp_extract(regexp_replace(coalesce(phone_raw,''), '[^0-9]', ''), '([0-9]{10})$', 1)
# MAGIC       ELSE NULL
# MAGIC     END AS phone_std
# MAGIC   FROM store_mapped
# MAGIC ),
# MAGIC 
# MAGIC /* 5) deduplicate: prefer rows with valid phone_std, then non-null manager, else arbitrary */
# MAGIC ranked AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     ROW_NUMBER() OVER (
# MAGIC       PARTITION BY store_id_int
# MAGIC       ORDER BY
# MAGIC         CASE WHEN phone_std IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         CASE WHEN manager_std IS NOT NULL AND trim(manager_std) <> '' THEN 1 ELSE 0 END DESC,
# MAGIC         store_name_canonical ASC
# MAGIC     ) AS rn
# MAGIC   FROM phone_clean
# MAGIC )
# MAGIC 
# MAGIC SELECT
# MAGIC   store_id_int                  AS store_id,
# MAGIC   store_name_canonical          AS store_name,
# MAGIC   city_clean                    AS city,
# MAGIC   region_clean                  AS region,
# MAGIC   initcap(trim(manager_std))    AS manager,
# MAGIC   phone_std                     AS phone
# MAGIC FROM ranked
# MAGIC WHERE rn = 1
# MAGIC   AND store_id_int IS NOT NULL
# MAGIC ;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# old

# CELL ********************

# MAGIC %%sql
# MAGIC -- DROP target if you want to recreate during development
# MAGIC DROP TABLE IF EXISTS Silver_LH.Store_Data;
# MAGIC 
# MAGIC -- Create cleaned table using Spark SQL only
# MAGIC CREATE TABLE Silver_LH.Store_Data
# MAGIC USING DELTA
# MAGIC AS
# MAGIC 
# MAGIC WITH raw AS (
# MAGIC   SELECT * FROM Bronze_LH.Raw_Store_Data
# MAGIC ),
# MAGIC 
# MAGIC /* 1) canonicalize and cast store id (note backticks for column name with space) */
# MAGIC id_cast AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN trim(`store id`) RLIKE '^[0-9]+$' THEN CAST(trim(`store id`) AS INT)
# MAGIC       ELSE NULL
# MAGIC     END AS store_id_int
# MAGIC   FROM raw
# MAGIC ),
# MAGIC 
# MAGIC /* 2) normalize text columns: trim and title-case store name / city / manager */
# MAGIC text_norm AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     initcap(trim(`Store Name`)) AS store_name_std,
# MAGIC     initcap(trim(city))            AS city_std,
# MAGIC     initcap(trim(manager))         AS manager_std,
# MAGIC     trim(Region)                   AS region_raw,
# MAGIC     trim(Phone)                    AS phone_raw
# MAGIC   FROM id_cast
# MAGIC ),
# MAGIC 
# MAGIC /* 3) standardize region values to canonical set (South, North, East, West, Unknown) */
# MAGIC region_std AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     CASE
# MAGIC       WHEN lower(region_raw) IN ('south','s') THEN 'South'
# MAGIC       WHEN lower(region_raw) IN ('north','n') THEN 'North'
# MAGIC       WHEN lower(region_raw) IN ('east','e') THEN 'East'
# MAGIC       WHEN lower(region_raw) IN ('west','w') THEN 'West'
# MAGIC       WHEN lower(region_raw) IN ('south ','southindia','south india','s-o-u-t-h') THEN 'South'
# MAGIC       WHEN lower(region_raw) IN ('south west','southwest') THEN 'South-West'
# MAGIC       WHEN lower(region_raw) IN ('north east','northeast') THEN 'North-East'
# MAGIC       WHEN region_raw IS NULL OR trim(region_raw) = '' THEN 'Unknown'
# MAGIC       ELSE initcap(lower(region_raw))
# MAGIC     END AS region_std
# MAGIC   FROM text_norm
# MAGIC ),
# MAGIC 
# MAGIC /* 4) normalize phone: remove non-digits; keep only 10-digit numbers; else NULL */
# MAGIC phone_clean AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     regexp_replace(coalesce(phone_raw,''), '[^0-9]', '') AS phone_digits,
# MAGIC     CASE
# MAGIC       WHEN length(regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')) = 10
# MAGIC         THEN regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')
# MAGIC       WHEN length(regexp_replace(coalesce(phone_raw,''), '[^0-9]', '')) = 11
# MAGIC            AND regexp_replace(coalesce(phone_raw,''), '[^0-9]', '') RLIKE '^(0|91)[0-9]{9}$'
# MAGIC         THEN substr(regexp_replace(coalesce(phone_raw,''), '[^0-9]', ''), -10, 10)
# MAGIC       ELSE NULL
# MAGIC     END AS phone_std
# MAGIC   FROM region_std
# MAGIC ),
# MAGIC 
# MAGIC /* 5) deduplicate: prefer rows with valid phone_std, then non-null manager, else arbitrary */
# MAGIC ranked AS (
# MAGIC   SELECT
# MAGIC     *,
# MAGIC     ROW_NUMBER() OVER (
# MAGIC       PARTITION BY store_id_int
# MAGIC       ORDER BY
# MAGIC         CASE WHEN phone_std IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         CASE WHEN manager_std IS NOT NULL THEN 1 ELSE 0 END DESC,
# MAGIC         store_name_std ASC
# MAGIC     ) AS rn
# MAGIC   FROM phone_clean
# MAGIC )
# MAGIC 
# MAGIC SELECT
# MAGIC   store_id_int                  AS store_id,
# MAGIC   store_name_std                AS store_name,
# MAGIC   city_std                      AS city,
# MAGIC   region_std                    AS region,
# MAGIC   manager_std                   AS manager,
# MAGIC   phone_std                     AS phone
# MAGIC FROM ranked
# MAGIC WHERE rn = 1
# MAGIC   AND store_id_int IS NOT NULL
# MAGIC ;


# METADATA ********************

# META {
# META   "language": "sparksql",
# META   "language_group": "synapse_pyspark"
# META }
