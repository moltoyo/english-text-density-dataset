# Data dictionary

`measurements.csv` has one row per rendered page. Core fields: `fixture_id`, `case_id`, paper/font/size/spacing/margins, `page`, `page_status`, words, characters with and without normalized spaces, lines and a page-text SHA-256. It contains no page text.

`summary.csv` has one row per fixture-layout case. It reports complete/partial page counts plus mean, median, minimum and maximum completed-page words and mean characters with/without spaces.

`factor-means.csv` contains descriptive marginal means across the balanced matrix. They are not population estimates. `manifest.json` binds the frozen inputs and output hashes. JSON equivalents retain environment and per-case provenance.

