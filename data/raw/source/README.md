# Source data register

## Selected source

- **Dataset:** Online Retail II
- **Publisher:** UCI Machine Learning Repository
- **Dataset author / citation:** Chen, D. (2012)
- **Coverage:** 01/12/2009–09/12/2011
- **Instances reported by UCI:** 1,067,371
- **Downloaded archive:** `online_retail_ii.zip`
- **Extracted workbook:** `online_retail_II.xlsx`
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Dataset page:** <https://archive.ics.uci.edu/dataset/502/online+retail+ii>
- **DOI:** <https://doi.org/10.24432/C5CG6D>
- **Access date:** 2026-08-05

## Reproducible download

Run from the project root:

```bash
./scripts/download_data.sh
```

Verified local SHA-256 values from the 2026-08-05 download:

```text
bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980  online_retail_II.xlsx
572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb  online_retail_ii.zip
```

Checksums can change if UCI republishes the archive. In that case, revalidate the dataset page, schema and licence before accepting the new file.

## Redistribution decision

The workbook and archive are kept out of Git because they are large source artifacts. The repository stores attribution, download instructions and transformation code. Anyone reproducing the project should obtain the data from UCI and comply with CC BY 4.0.
