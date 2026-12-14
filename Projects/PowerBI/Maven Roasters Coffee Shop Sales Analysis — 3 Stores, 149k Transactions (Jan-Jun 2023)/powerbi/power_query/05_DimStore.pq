let
    Source = RawTransactions,
    SelectedColumns = Table.SelectColumns(Source, {"StoreID", "StoreLocation"}),
    DistinctStores = Table.Distinct(SelectedColumns, {"StoreID"}),
    AddedCity = Table.AddColumn(DistinctStores, "City", each "New York", type text),
    AddedState = Table.AddColumn(AddedCity, "State", each "NY", type text),
    AddedHours = Table.AddColumn(AddedState, "OperatingHours", each if [StoreID] = 3 then "7:00 AM - 7:59 PM" else "6:00 AM - 8:59 PM", type text),
    SortedStores = Table.Sort(AddedHours, {{"StoreID", Order.Ascending}})
in
    SortedStores
