let
    Source = RawTransactions,
    SelectedColumns = Table.SelectColumns(Source, {
        "TransactionID",
        "TransactionDate",
        "TransactionTime",
        "TimeKey",
        "StoreID",
        "ProductID",
        "TransactionQty",
        "UnitPrice",
        "Revenue"
    }),
    SortedRows = Table.Sort(SelectedColumns, {{"TransactionID", Order.Ascending}})
in
    SortedRows
