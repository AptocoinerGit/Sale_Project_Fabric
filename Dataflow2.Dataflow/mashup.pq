[StagingDefinition = [Kind = "FastCopy"]]
section Section1;
[DataDestinations = {[Definition = [Kind = "Reference", QueryName = "Raw_Product_Data_DataDestination", IsNewTarget = true], Settings = [Kind = "Automatic", TypeSettings = [Kind = "Table"]]]}]
shared Raw_Product_Data = let
  Source = Excel.Workbook(Web.Contents("https://www.dropbox.com/scl/fi/w1d107gy1xqo498y6krok/Raw_Sales_Data.xlsx?rlkey=sl2w4j0hnqguax6k99y0e6xf8&st=asbwfj6h&dl=1"), null, true),
  #"Navigation 1" = Source{[Item = "Raw_Product_Data", Kind = "Sheet"]}[Data],
  #"Changed column type" = Table.TransformColumnTypes(#"Navigation 1", {{"Column1", type text}, {"Column2", type text}, {"Column3", type text}, {"Column4", type text}}),
  #"Promoted headers" = Table.PromoteHeaders(#"Changed column type", [PromoteAllScalars = true]),
  #"Replaced value" = Table.ReplaceValue(#"Promoted headers", "P-2", "P002", Replacer.ReplaceText, {"product_id"}),
  #"Replaced value 1" = Table.ReplaceValue(#"Replaced value", "_", "", Replacer.ReplaceText, {"product_id"}),
  #"Uppercased text" = Table.TransformColumns(#"Replaced value 1", {{"product_id", each Text.Upper(_), type nullable text}}),
  #"Lowercased text" = Table.TransformColumns(#"Uppercased text", {{"category", each Text.Lower(_), type nullable text}}),
  #"Lowercased text 1" = Table.TransformColumns(#"Lowercased text", {{"Product Name", each Text.Lower(_), type nullable text}}),
  #"Lowercased text 2" = Table.TransformColumns(#"Lowercased text 1", {{"SubCategory", each Text.Lower(_), type nullable text}}),
  #"Replaced value 2" = Table.ReplaceValue(#"Lowercased text 2", "40k", 40000, Replacer.ReplaceValue, {"cost price"}),
  #"Replaced value 3" = Table.ReplaceValue(#"Replaced value 2", "N/A", null, Replacer.ReplaceValue, {"cost price"}),
  #"Replaced value 4" = Table.ReplaceValue(#"Replaced value 3", "55k", 55000, Replacer.ReplaceValue, {"sellingPrice"}),
  #"Replaced value 5" = Table.ReplaceValue(#"Replaced value 4", "sixty thousand", 60000, Replacer.ReplaceValue, {"sellingPrice"}),
  #"Changed column type 1" = Table.TransformColumnTypes(#"Replaced value 5", {{"sellingPrice", Int64.Type}, {"cost price", Int64.Type}}),
  #"Replaced value 6" = Table.ReplaceValue(#"Changed column type 1", " ", "", Replacer.ReplaceText, {"Product Name"}),
  #"Replaced value 7" = Table.ReplaceValue(#"Replaced value 6", "-", "", Replacer.ReplaceText, {"Product Name"}),
  #"Replaced value 8" = Table.ReplaceValue(#"Replaced value 7", null, 0, Replacer.ReplaceValue, {"cost price"}),
  #"Replaced value 9" = Table.ReplaceValue(#"Replaced value 8", null, 0, Replacer.ReplaceValue, {"sellingPrice"}),
  #"Changed column type 2" = Table.TransformColumnTypes(#"Replaced value 9", {{"cost price", Int64.Type}, {"sellingPrice", Int64.Type}}),
  #"Replaced value 10" = Table.ReplaceValue(#"Changed column type 2", "electronic", "electronics", Replacer.ReplaceValue, {"category"}),
  #"Replaced value 11" = Table.ReplaceValue(#"Replaced value 10", "clothng", "clothing", Replacer.ReplaceValue, {"category"}),
  #"Replaced value 12" = Table.ReplaceValue(#"Replaced value 11", "home appliance", "homeappliance", Replacer.ReplaceValue, {"category"}),
  #"Removed duplicates" = Table.Distinct(#"Replaced value 12"),
  #"Trimmed text" = Table.TransformColumns(#"Removed duplicates", {{"product_id", each Text.Trim(Text.From(_)), type nullable text}, {"Product Name", each Text.Trim(Text.From(_)), type nullable text}, {"category", each Text.Trim(Text.From(_)), type nullable text}, {"SubCategory", each Text.Trim(Text.From(_)), type nullable text}, {"cost price", each Text.Trim(Text.From(_)), type nullable text}, {"sellingPrice", each Text.Trim(Text.From(_)), type nullable text}})
in
  #"Trimmed text";
[DataDestinations = {[Definition = [Kind = "Reference", QueryName = "Raw_Store_Data_DataDestination", IsNewTarget = true], Settings = [Kind = "Automatic", TypeSettings = [Kind = "Table"]]]}]
shared Raw_Store_Data = let
  Source = Excel.Workbook(Web.Contents("https://www.dropbox.com/scl/fi/w1d107gy1xqo498y6krok/Raw_Sales_Data.xlsx?rlkey=sl2w4j0hnqguax6k99y0e6xf8&st=asbwfj6h&dl=1"), null, true),
  #"Navigation 1" = Source{[Item = "Raw_Store_Data", Kind = "Sheet"]}[Data],
  #"Promoted headers" = Table.PromoteHeaders(#"Navigation 1", [PromoteAllScalars = true]),
  #"Changed column type" = Table.TransformColumnTypes(#"Promoted headers", {{"store id", Int64.Type}, {"Store Name", type text}, {"city", type text}, {"Region", type text}, {"manager", type text}}),
  #"Lowercased text" = Table.TransformColumns(#"Changed column type", {{"city", each Text.Lower(_), type nullable text}}),
  #"Lowercased text 1" = Table.TransformColumns(#"Lowercased text", {{"Region", each Text.Lower(_), type nullable text}}),
  #"Lowercased text 2" = Table.TransformColumns(#"Lowercased text 1", {{"Store Name", each Text.Lower(_), type nullable text}}),
  #"Replaced value" = Table.ReplaceValue(#"Lowercased text 2", "-", " ", Replacer.ReplaceText, {"Store Name"}),
  #"Replaced value 1" = Table.ReplaceValue(#"Replaced value", "-", "", Replacer.ReplaceValue, {"Phone"}),
  #"Replaced value 2" = Table.ReplaceValue(#"Replaced value 1", "98765-43210", 9876543210, Replacer.ReplaceValue, {"Phone"}),
  #"Replaced value 3" = Table.ReplaceValue(#"Replaced value 2", null, 0, Replacer.ReplaceValue, {"Phone"}),
  #"Lowercased text 3" = Table.TransformColumns(#"Replaced value 3", {{"manager", each Text.Lower(_), type nullable text}}),
  #"Replaced value 4" = Table.ReplaceValue(#"Lowercased text 3", null, "N/A", Replacer.ReplaceValue, {"manager"}),
  #"Removed duplicates" = Table.Distinct(#"Replaced value 4"),
  #"Trimmed text" = Table.TransformColumns(#"Removed duplicates", {{"store id", each Text.Trim(Text.From(_)), type nullable text}, {"Store Name", each Text.Trim(Text.From(_)), type nullable text}, {"city", each Text.Trim(Text.From(_)), type nullable text}, {"Region", each Text.Trim(Text.From(_)), type nullable text}, {"manager", each Text.Trim(Text.From(_)), type nullable text}, {"Phone", each Text.Trim(Text.From(_)), type nullable text}}),
  #"Changed column type 1" = Table.TransformColumnTypes(#"Trimmed text", {{"store id", Int64.Type}, {"Phone", Int64.Type}})
in
  #"Changed column type 1";
[DataDestinations = {[Definition = [Kind = "Reference", QueryName = "Raw_Sales_Transactions_DataDestination", IsNewTarget = true], Settings = [Kind = "Automatic", TypeSettings = [Kind = "Table"]]]}]
shared Raw_Sales_Transactions = let
  Source = Excel.Workbook(Web.Contents("https://www.dropbox.com/scl/fi/w1d107gy1xqo498y6krok/Raw_Sales_Data.xlsx?rlkey=sl2w4j0hnqguax6k99y0e6xf8&st=asbwfj6h&dl=1"), null, true),
  #"Navigation 1" = Source{[Item = "Raw_Sales_Transactions", Kind = "Sheet"]}[Data],
  #"Promoted headers" = Table.PromoteHeaders(#"Navigation 1", [PromoteAllScalars = true]),
  #"Changed column type" = Table.TransformColumnTypes(#"Promoted headers", {{"sale_id", Int64.Type}, {"product", type text}, {"store", type text}, {"date", type date}}),
  #"Lowercased text" = Table.TransformColumns(#"Changed column type", {{"product", each Text.Lower(_), type nullable text}}),
  #"Replaced value" = Table.ReplaceValue(#"Lowercased text", " ", "", Replacer.ReplaceText, {"product"}),
  #"Replaced value 1" = Table.ReplaceValue(#"Replaced value", "-", "", Replacer.ReplaceText, {"product"}),
  #"Lowercased text 1" = Table.TransformColumns(#"Replaced value 1", {{"store", each Text.Lower(_), type nullable text}}),
  #"Replaced value 2" = Table.ReplaceValue(#"Lowercased text 1", "-", " ", Replacer.ReplaceText, {"store"}),
  #"Replaced value 3" = Table.ReplaceValue(#"Replaced value 2", "eight", 8, Replacer.ReplaceValue, {"quantity"}),
  #"Replaced value 4" = Table.ReplaceValue(#"Replaced value 3", "two", 2, Replacer.ReplaceValue, {"quantity"}),
  #"Replaced value 5" = Table.ReplaceValue(#"Replaced value 4", "fifteen", 15, Replacer.ReplaceValue, {"quantity"}),
  #"Replaced value 6" = Table.ReplaceValue(#"Replaced value 5", "竄ｹ40,000", 40000, Replacer.ReplaceValue, {"revenue"}),
  #"Replaced value 7" = Table.ReplaceValue(#"Replaced value 6", "竄ｹ35,000", 35000, Replacer.ReplaceValue, {"revenue"}),
  #"Replaced value 8" = Table.ReplaceValue(#"Replaced value 7", "60k", 60000, Replacer.ReplaceValue, {"revenue"}),
  #"Replaced value 9" = Table.ReplaceValue(#"Replaced value 8", "竄ｹ8,00,000", 800000, Replacer.ReplaceValue, {"revenue"}),
  #"Replaced value 10" = Table.ReplaceValue(#"Replaced value 9", "2.75L", 275000, Replacer.ReplaceValue, {"revenue"}),
  #"Replaced value 11" = Table.ReplaceValue(#"Replaced value 10", "2L", 200000, Replacer.ReplaceValue, {"cost"}),
  #"Replaced value 12" = Table.ReplaceValue(#"Replaced value 11", "sixteen thousand", 16000, Replacer.ReplaceValue, {"cost"}),
  #"Replaced value 13" = Table.ReplaceValue(#"Replaced value 12", "竄ｹ24,000", 24000, Replacer.ReplaceValue, {"cost"}),
  #"Replaced value 14" = Table.ReplaceValue(#"Replaced value 13", "42k", 42000, Replacer.ReplaceValue, {"cost"}),
  #"Replaced value 15" = Table.ReplaceValue(#"Replaced value 14", "竄ｹ20,000", 20000, Replacer.ReplaceValue, {"cost"}),
  #"Replaced value 16" = Table.ReplaceValue(#"Replaced value 15", "竄ｹ16,000", 16000, Replacer.ReplaceValue, {"profit"}),
  #"Replaced value 17" = Table.ReplaceValue(#"Replaced value 16", "18k", 18000, Replacer.ReplaceValue, {"profit"}),
  #"Replaced value 18" = Table.ReplaceValue(#"Replaced value 17", "竄ｹ15,000", 15000, Replacer.ReplaceValue, {"profit"}),
  #"Removed duplicates" = Table.Distinct(#"Replaced value 18"),
  #"Trimmed text" = Table.TransformColumns(#"Removed duplicates", {{"sale_id", each Text.Trim(Text.From(_)), type nullable text}, {"product", each Text.Trim(Text.From(_)), type nullable text}, {"store", each Text.Trim(Text.From(_)), type nullable text}, {"date", each Text.Trim(Text.From(_)), type nullable text}, {"quantity", each Text.Trim(Text.From(_)), type nullable text}, {"revenue", each Text.Trim(Text.From(_)), type nullable text}, {"cost", each Text.Trim(Text.From(_)), type nullable text}, {"profit", each Text.Trim(Text.From(_)), type nullable text}})
in
  #"Trimmed text";
[DataDestinations = {[Definition = [Kind = "Reference", QueryName = "Raw_Date_Data_DataDestination", IsNewTarget = true], Settings = [Kind = "Automatic", TypeSettings = [Kind = "Table"]]]}]
shared Raw_Date_Data = let
  Source = Excel.Workbook(Web.Contents("https://www.dropbox.com/scl/fi/w1d107gy1xqo498y6krok/Raw_Sales_Data.xlsx?rlkey=sl2w4j0hnqguax6k99y0e6xf8&st=asbwfj6h&dl=1"), null, true),
  #"Navigation 1" = Source{[Item = "Raw_Date_Data", Kind = "Sheet"]}[Data],
  #"Promoted headers" = Table.PromoteHeaders(#"Navigation 1", [PromoteAllScalars = true]),
  #"Changed column type" = Table.TransformColumnTypes(#"Promoted headers", {{"date", type date}, {"month", type text}, {"yr", Int64.Type}}),
  #"Replaced value" = Table.ReplaceValue(#"Changed column type", 23, 2023, Replacer.ReplaceValue, {"yr"}),
  #"Replaced value 1" = Table.ReplaceValue(#"Replaced value", "three", 3, Replacer.ReplaceValue, {"monthno"}),
  #"Replaced value 2" = Table.ReplaceValue(#"Replaced value 1", "february", "feb", Replacer.ReplaceValue, {"month"}),
  #"Lowercased text" = Table.TransformColumns(#"Replaced value 2", {{"month", each Text.Lower(_), type nullable text}}),
  #"Replaced value 3" = Table.ReplaceValue(#"Lowercased text", #date(2023, 2, 1), 20230201, Replacer.ReplaceValue, {"datekey"}),
  #"Replaced value 4" = Table.ReplaceValue(#"Replaced value 3", 202303, 20230103, Replacer.ReplaceValue, {"datekey"}),
  #"Replaced value 5" = Table.ReplaceValue(#"Replaced value 4", null, 20230104, Replacer.ReplaceValue, {"datekey"}),
  #"Removed duplicates" = Table.Distinct(#"Replaced value 5"),
  #"Trimmed text" = Table.TransformColumns(#"Removed duplicates", {{"datekey", each Text.Trim(Text.From(_)), type nullable text}, {"date", each Text.Trim(Text.From(_)), type nullable text}, {"month", each Text.Trim(Text.From(_)), type nullable text}, {"monthno", each Text.Trim(Text.From(_)), type nullable text}, {"yr", each Text.Trim(Text.From(_)), type nullable text}})
in
  #"Trimmed text";
shared Raw_Product_Data_DataDestination = let
  Pattern = Lakehouse.Contents([HierarchicalNavigation = null, CreateNavigationProperties = false, EnableFolding = false]),
  Navigation_1 = Pattern{[workspaceId = "74e88b4c-f8a4-4451-95e1-00a622129102"]}[Data],
  Navigation_2 = Navigation_1{[lakehouseId = "a88036a1-6918-4513-9bdd-352e381e8139"]}[Data],
  TableNavigation = Navigation_2{[Id = "Product_Data_G2", ItemKind = "Table"]}?[Data]?
in
  TableNavigation;
shared Raw_Store_Data_DataDestination = let
  Pattern = Lakehouse.Contents([HierarchicalNavigation = null, CreateNavigationProperties = false, EnableFolding = false]),
  Navigation_1 = Pattern{[workspaceId = "74e88b4c-f8a4-4451-95e1-00a622129102"]}[Data],
  Navigation_2 = Navigation_1{[lakehouseId = "a88036a1-6918-4513-9bdd-352e381e8139"]}[Data],
  TableNavigation = Navigation_2{[Id = "Store_Data_G2", ItemKind = "Table"]}?[Data]?
in
  TableNavigation;
shared Raw_Sales_Transactions_DataDestination = let
  Pattern = Lakehouse.Contents([HierarchicalNavigation = null, CreateNavigationProperties = false, EnableFolding = false]),
  Navigation_1 = Pattern{[workspaceId = "74e88b4c-f8a4-4451-95e1-00a622129102"]}[Data],
  Navigation_2 = Navigation_1{[lakehouseId = "a88036a1-6918-4513-9bdd-352e381e8139"]}[Data],
  TableNavigation = Navigation_2{[Id = "Sales_Transactions_G2", ItemKind = "Table"]}?[Data]?
in
  TableNavigation;
shared Raw_Date_Data_DataDestination = let
  Pattern = Lakehouse.Contents([HierarchicalNavigation = null, CreateNavigationProperties = false, EnableFolding = false]),
  Navigation_1 = Pattern{[workspaceId = "74e88b4c-f8a4-4451-95e1-00a622129102"]}[Data],
  Navigation_2 = Navigation_1{[lakehouseId = "a88036a1-6918-4513-9bdd-352e381e8139"]}[Data],
  TableNavigation = Navigation_2{[Id = "Date_Data_G2", ItemKind = "Table"]}?[Data]?
in
  TableNavigation;
