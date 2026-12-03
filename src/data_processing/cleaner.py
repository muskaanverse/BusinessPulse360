"""
BusinessPulse 360: Data Cleaning & Transformation Pipeline
Transforms raw uploaded files into clean, analysis-ready DataFrames.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple
import pandas as pd
import numpy as np


@dataclass
class CleaningReport:
    initial_rows: int
    final_rows: int
    duplicates_removed: int
    nulls_imputed: int
    dates_standardized: int
    modifications: List[str] = field(default_factory=list)


class DataCleaner:
    """
    Cleans raw customer, sales, or order datasets with verifiable audit logs.
    """

    def clean(
        self,
        df: pd.DataFrame,
        drop_duplicates: bool = True,
        impute_categoricals: bool = True,
        standardize_dates: bool = True,
        trim_strings: bool = True
    ) -> Tuple[pd.DataFrame, CleaningReport]:
        if df is None or df.empty:
            return pd.DataFrame(), CleaningReport(0, 0, 0, 0, 0, ["Empty dataset provided."])

        cleaned = df.copy()
        initial_rows = len(cleaned)
        modifications: List[str] = []
        duplicates_removed = 0
        nulls_imputed = 0
        dates_standardized = 0

        # 1. Deduplication
        if drop_duplicates:
            dup_count = int(cleaned.duplicated().sum())
            if dup_count > 0:
                cleaned = cleaned.drop_duplicates(keep="first")
                duplicates_removed = dup_count
                modifications.append(f"Removed {dup_count} duplicate rows (kept first occurrence).")

        # 2. String trimming & normalization
        if trim_strings:
            string_cols = [
                col for col in cleaned.columns
                if pd.api.types.is_string_dtype(cleaned[col]) or pd.api.types.is_object_dtype(cleaned[col])
            ]
            for col in string_cols:
                # Strip leading/trailing whitespaces
                cleaned[col] = cleaned[col].astype(str).str.strip()
                # Replace stringified 'nan', 'null', 'None' with actual np.nan
                cleaned[col] = cleaned[col].replace(["nan", "null", "None", "NULL", "NaN", ""], np.nan)
            modifications.append(f"Trimmed whitespace and normalized null literals across {len(string_cols)} text columns.")

        # 3. Numeric currency cleaning
        for col in cleaned.columns:
            if pd.api.types.is_string_dtype(cleaned[col]) or pd.api.types.is_object_dtype(cleaned[col]):
                sample_vals = cleaned[col].dropna().astype(str).head(10)
                if any(sample_vals.str.contains(r"[\$R€£¥,]", regex=True)):
                    try:
                        # Clean currency symbols and commas
                        cleaned[col] = (
                            cleaned[col]
                            .astype(str)
                            .str.replace(r"[^\d.-]", "", regex=True)
                        )
                        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
                        modifications.append(f"Sanitized currency and numeric formatting in column '{col}'.")
                    except Exception:
                        pass

        # 4. Date Standardization
        if standardize_dates:
            for col in cleaned.columns:
                if any(k in col.lower() for k in ["date", "time", "timestamp"]):
                    if not pd.api.types.is_datetime64_any_dtype(cleaned[col]):
                        try:
                            cleaned[col] = pd.to_datetime(cleaned[col], errors="coerce")
                            dates_standardized += 1
                            modifications.append(f"Standardized timestamp format for '{col}'.")
                        except Exception:
                            pass

        # 5. Impute Categoricals
        if impute_categoricals:
            obj_cols = [
                col for col in cleaned.columns
                if pd.api.types.is_string_dtype(cleaned[col]) or pd.api.types.is_object_dtype(cleaned[col])
            ]
            for col in obj_cols:
                null_count = int(cleaned[col].isna().sum())
                if null_count > 0:
                    cleaned[col] = cleaned[col].fillna("Unknown")
                    nulls_imputed += null_count
                    modifications.append(f"Imputed {null_count} missing values in '{col}' with 'Unknown'.")

        final_rows = len(cleaned)
        report = CleaningReport(
            initial_rows=initial_rows,
            final_rows=final_rows,
            duplicates_removed=duplicates_removed,
            nulls_imputed=nulls_imputed,
            dates_standardized=dates_standardized,
            modifications=modifications
        )

        return cleaned, report
