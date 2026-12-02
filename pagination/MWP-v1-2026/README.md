# Words and Characters per Page in Controlled Layouts
Version MWP-v1-2026 · Moltoyo

This dataset describes 64 controlled PDF layouts and 1,181 pages rendered from two original synthetic English fixtures. Full and final partial pages are labeled separately. See the [study](https://moltoyo.com/research/words-per-page-study), the methodology, the data dictionary and the licence notes. Original Moltoyo data and fixtures are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Reproduction requires Python 3.12.14, ReportLab 4.4.9, Poppler 24.02.0 and exactly the DejaVu 2.37 font files recorded in `f01-protocol-frozen.json`. Run `python3 run_final.py` and compare the output hashes to `manifest.json`. To verify the retained statistics directly, run `node independent_check.mjs .`. Font binaries and generated PDFs are excluded.
