"""
Unit Tests: Data Cleaner & Transformation Pipeline
"""

import pytest
import pandas as pd
import numpy as np
from src.data_processing.cleaner import DataCleaner


def test_cleaner_deduplication():
    df = pd.DataFrame({
        "order_id": ["O1", "O2", "O1"],
        "category": ["A", "B", "A"],
        "price": [10.0, 20.0, 10.0]
    })
    cleaner = DataCleaner()
    cleaned_df, report = cleaner.clean(df, drop_duplicates=True)

    assert report.initial_rows == 3
    assert report.final_rows == 2
    assert report.duplicates_removed == 1
    assert len(cleaned_df) == 2


def test_cleaner_string_trimming_and_null_imputation():
    df = pd.DataFrame({
        "order_id": ["O1", "O2", "O3"],
        "category": ["  Electronics  ", "nan", None],
        "state": ["SP", "RJ", ""]
    })
    cleaner = DataCleaner()
    cleaned_df, report = cleaner.clean(df, impute_categoricals=True, trim_strings=True)

    assert cleaned_df["category"].iloc[0] == "Electronics"
    # 'nan' and None should be imputed to 'Unknown'
    assert cleaned_df["category"].iloc[1] == "Unknown"
    assert cleaned_df["category"].iloc[2] == "Unknown"
    assert report.nulls_imputed >= 2


def test_cleaner_currency_formatting():
    df = pd.DataFrame({
        "order_id": ["O1", "O2", "O3"],
        "amount": ["$149.99", "$2,450.50", "99.00"]
    })
    cleaner = DataCleaner()
    cleaned_df, report = cleaner.clean(df)

    assert pd.api.types.is_numeric_dtype(cleaned_df["amount"])
    assert cleaned_df["amount"].iloc[0] == 149.99
    assert cleaned_df["amount"].iloc[1] == 2450.50
