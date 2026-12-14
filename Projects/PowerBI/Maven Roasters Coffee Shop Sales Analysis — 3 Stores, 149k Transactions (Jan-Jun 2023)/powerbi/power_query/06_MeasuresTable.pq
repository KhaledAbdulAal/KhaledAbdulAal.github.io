let
    Source = #table({"DummyColumn"}, {{1}}),
    RemovedDummy = Table.RemoveColumns(Source, {"DummyColumn"})
in
    RemovedDummy
