let
    Raw = File.Contents(SourcePath),
    Rows = Csv.Document(Raw, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Rows, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"device", type text}, {"variant", type text}, {"visitors", type number}, {"orders", type number}, {"contacts", type number}, {"conversion", type number}, {"help_rate", type number}}, "en-NZ")
in
    Typed