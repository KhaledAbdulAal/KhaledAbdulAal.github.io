// Parameter: SourceFilePath
"/downloads/build/Maven Roasters Coffee Shop Sales Analysis — 3 Stores, 149k Transactions (Jan-Jun 2023)/Coffee Shop Sales.xlsx" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// Staging Query: RawTransactions (Load disabled)
let
    Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),
    Transactions_Sheet = Source{[Item="Transactions",Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(Transactions_Sheet, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(PromotedHeaders, {
        {"transaction_id", Int64.Type},
        {"transaction_date", type date},
        {"transaction_time", type time},
        {"transaction_qty", Int64.Type},
        {"store_id", Int64.Type},
        {"store_location", type text},
        {"product_id", Int64.Type},
        {"unit_price", Currency.Type},
        {"product_category", type text},
        {"product_type", type text},
        {"product_detail", type text}
    }),
    TrimmedText = Table.TransformColumns(TypedColumns, {
        {"store_location", Text.Trim, type text},
        {"product_category", Text.Trim, type text},
        {"product_type", Text.Trim, type text},
        {"product_detail", Text.Trim, type text}
    }),
    ValidatedRows = Table.SelectRows(TrimmedText, each [transaction_id] <> null and [transaction_qty] > 0 and [unit_price] > 0),
    AddedRevenue = Table.AddColumn(ValidatedRows, "Revenue", each Number.Round([transaction_qty] * Number.From([unit_price]), 2), Currency.Type),
    AddedTimeKey = Table.AddColumn(AddedRevenue, "TimeKey", each Time.Hour([transaction_time]) * 100 + Time.Minute([transaction_time]), Int64.Type),
    RenamedColumns = Table.RenameColumns(AddedTimeKey, {
        {"transaction_id", "TransactionID"},
        {"transaction_date", "TransactionDate"},
        {"transaction_time", "TransactionTime"},
        {"transaction_qty", "TransactionQty"},
        {"store_id", "StoreID"},
        {"store_location", "StoreLocation"},
        {"product_id", "ProductID"},
        {"unit_price", "UnitPrice"},
        {"product_category", "ProductCategory"},
        {"product_type", "ProductType"},
        {"product_detail", "ProductDetail"}
    })
in
    RenamedColumns
