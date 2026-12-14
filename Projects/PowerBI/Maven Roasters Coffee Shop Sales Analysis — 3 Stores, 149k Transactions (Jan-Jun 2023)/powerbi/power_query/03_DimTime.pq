let
    MinuteList = {0..1439},
    BaseTable = Table.FromList(MinuteList, Splitter.SplitByNothing(), {"MinuteOfDay"}, null, ExtraValues.Error),
    AddHour = Table.AddColumn(BaseTable, "Hour", each Number.IntegerDivide([MinuteOfDay], 60), Int64.Type),
    AddMinute = Table.AddColumn(AddHour, "Minute", each Number.Mod([MinuteOfDay], 60), Int64.Type),
    AddTimeKey = Table.AddColumn(AddMinute, "TimeKey", each [Hour] * 100 + [Minute], Int64.Type),
    AddTimeValue = Table.AddColumn(AddTimeKey, "TimeValue", each #time([Hour], [Minute], 0), type time),
    AddHourLabel = Table.AddColumn(AddTimeValue, "HourLabel", each Time.ToText(#time([Hour], 0, 0), "hh:mm tt"), type text),
    AddHour24Label = Table.AddColumn(AddHourLabel, "Hour24Label", each Text.PadStart(Text.From([Hour]), 2, "0") & ":00", type text),
    AddTimePeriod = Table.AddColumn(AddHour24Label, "TimePeriod", each
        if [Hour] < 6 then "Late Night"
        else if [Hour] < 12 then "Morning"
        else if [Hour] < 17 then "Afternoon"
        else "Evening", type text),
    AddTimePeriodSort = Table.AddColumn(AddTimePeriod, "TimePeriodSort", each
        if [Hour] < 6 then 1
        else if [Hour] < 12 then 2
        else if [Hour] < 17 then 3
        else 4, Int64.Type),
    AddIsOperating = Table.AddColumn(AddTimePeriodSort, "IsOperatingHour", each if [Hour] >= 6 and [Hour] <= 20 then 1 else 0, Int64.Type),
    RemovedHelper = Table.RemoveColumns(AddIsOperating, {"MinuteOfDay"})
in
    RemovedHelper
