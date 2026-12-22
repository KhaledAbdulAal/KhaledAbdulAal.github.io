# Dataset Folder

Due to GitHub file size limits and redistribution best practices, the raw DataCo CSVs (~95 MB each) are **not committed** to this repository.

## Download Official Source
1. Download from Kaggle:  
   https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis
2. Place `DataCoSupplyChainDataset.csv` in the parent workspace folder.
3. Run the reproducible pipeline from the project root:
   ```bash
   python scripts/phase2_clean_data.py
   python scripts/phase3_build_star_schema.py
   python scripts/phase5_eda_rca.py
   ```
This regenerates `data/Cleaned/DataCo_Cleaned.csv`, all 6 `data/StarSchema/*.csv` tables, and all 21 `data/EDA/*.csv` summary tables with **`$0.000000` reconciliation variance**.
