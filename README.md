# p53-IHC glioma single-cell and dependency analyses

Code accompanying the manuscript "Single-cell landscape of p53-IHC aberrant gliomas shows a proliferation shift in the IDH-wild-type context" and the related dependency analyses.

## Contents

- `scripts/` — analysis and figure scripts (Python 3.11, R 4.5)
- `LICENSE` — MIT
- `CITATION.cff` — citation metadata

## Data

- Single-cell matrices: GEO accession pending (submitted 2026-12-04).
- Public data: DepMap 24Q2/25Q2, PRISM 24Q2, GDSC2, TCGA (cBioPortal), GSE131928.

## Requirements

- Python 3.11: pandas, numpy, scipy, matplotlib, openpyxl, python-docx
- R 4.5.2: Seurat 5, harmony, limma, edgeR, data.table, ggplot2

## Usage

Scripts are named by analysis stage (M0–M13 for single-cell; `build_*` for manuscript assembly). Paths point to the internal project layout and need adjustment for a fresh checkout.

## Citation

Please cite the manuscript. `CITATION.cff` will be updated with the DOI after archiving.

## License

MIT.
