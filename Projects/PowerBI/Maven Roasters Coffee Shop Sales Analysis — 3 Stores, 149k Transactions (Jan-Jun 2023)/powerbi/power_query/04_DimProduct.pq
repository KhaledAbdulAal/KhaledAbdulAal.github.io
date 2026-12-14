let
    Source = RawTransactions,
    SelectedColumns = Table.SelectColumns(Source, {"ProductID", "ProductCategory", "ProductType", "ProductDetail"}),
    DistinctProducts = Table.Distinct(SelectedColumns, {"ProductID"}),
    SortedProducts = Table.Sort(DistinctProducts, {{"ProductID", Order.Ascending}})
in
    SortedProducts
