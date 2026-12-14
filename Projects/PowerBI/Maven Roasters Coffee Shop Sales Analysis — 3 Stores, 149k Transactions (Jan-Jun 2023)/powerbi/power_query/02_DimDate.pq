let
    MinDate = List.Min(RawTransactions[TransactionDate]),
    MaxDate = List.Max(RawTransactions[TransactionDate]),
    DayCount = Duration.Days(MaxDate - MinDate) + 1,
    DateList = List.Dates(MinDate, DayCount, #duration(1, 0, 0, 0)),
    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    TypedDate = Table.TransformColumnTypes(DateTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNum = Table.AddColumn(AddYear, "QuarterNumber", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddQuarterNum, "Quarter", each "Q" & Text.From([QuarterNumber]), type text),
    AddMonthNum = Table.AddColumn(AddQuarter, "MonthNumber", each Date.Month([Date]), Int64.Type),
    AddMonthName = Table.AddColumn(AddMonthNum, "MonthName", each Date.MonthName([Date], "en-US"), type text),
    AddMonthShort = Table.AddColumn(AddMonthName, "MonthShort", each Text.Start([MonthName], 3), type text),
    AddYearMonth = Table.AddColumn(AddMonthShort, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),
    AddYearMonthSort = Table.AddColumn(AddYearMonth, "YearMonthSort", each [Year] * 100 + [MonthNumber], Int64.Type),
    AddDayOfMonth = Table.AddColumn(AddYearMonthSort, "DayOfMonth", each Date.Day([Date]), Int64.Type),
    AddDayName = Table.AddColumn(AddDayOfMonth, "DayName", each Date.DayOfWeekName([Date], "en-US"), type text),
    AddDayShort = Table.AddColumn(AddDayName, "DayShort", each Text.Start([DayName], 3), type text),
    AddDayNumber = Table.AddColumn(AddDayShort, "DayNumber", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type),
    AddWeekdayWeekend = Table.AddColumn(AddDayNumber, "WeekdayWeekend", each if [DayNumber] >= 6 then "Weekend" else "Weekday", type text),
    AddIsWeekend = Table.AddColumn(AddWeekdayWeekend, "IsWeekend", each if [DayNumber] >= 6 then 1 else 0, Int64.Type)
in
    AddIsWeekend
