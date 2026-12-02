# Methodology — MWP-v1-2026

The study asks how many whitespace-delimited words and Unicode code-point characters fit on completed pages when layout inputs are fixed. It renders two 7,200-word synthetic English fixtures created for Moltoyo. The fixtures differ in word-length composition but are not samples of real writing.

The orthogonal matrix contains A4 and Letter paper, DejaVu Sans and Serif 2.37, 11 and 12 pt, and leading of 1.0×, 1.15×, 1.5× and 2.0× font size. Every case uses 72 pt margins, 6 pt paragraph gaps, 80-word paragraphs, left alignment, no indent and no hyphenation.

ReportLab 4.4.9 renders invariant PDFs using explicitly registered TTF files. Font hashes are checked before rendering. Poppler 24.02.0 verifies the embedded DejaVu subset and extracts every page. Normalized extracted text must equal the exact assigned token stream page by page and in full. The final partial page is reported but excluded from completed-page summaries.

Collection started only after the protocol and fixtures were frozen by hash. Two full executions produced byte-identical JSON and CSV. A Node 24.22.1 checker independently reproduced case counts, means, medians and extrema.

The design isolates controlled layout factors but does not reproduce Microsoft Word, Google Docs, browsers, printers or search results. ReportLab's default Helvetica resource appears in PDF resource declarations, while all drawn study text is the independently verified embedded DejaVu font. Hinting is not separately manipulated or inferred. The results should be used as transparent planning ranges tied to explicit assumptions.

