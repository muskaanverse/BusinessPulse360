"""
Unit Tests: Data Quality & Validation Engine
"""

import pytest
import pandas as pd
import numpy as np
from src.data_processing.validator import DataValidator, ValidationReport


def test_empty_dataset_validation():
    validator = DataValidator()
    report = validator.audit(pd.DataFrame())
    assert report.total_rows == 0
    assert report.quality_score == 0.0
    assert report.is_valid_for_analytics is False
    assert len(report.issues) > 0


def test_duplicate_row_detection():
    data = {
        "order_id": ["ORD_1", "ORD_2", "ORD_1"],
        "customer_id": ["CUST_A", "CUST_B", "CUST_A"],
        "price": [100.0, 50.0, 100.0]
    }
    df = pd.DataFrame(data)
    validator = DataValidator()
    report = validator.audit(df)

    assert report.total_rows == 3
    assert report.duplicate_rows == 1
    dup_issues = [i for i in report.issues if i.issue_type == "duplicate"]
    assert len(dup_issues) == 1
    assert dup_issues[0].affected_count == 1


def test_negative_financial_values_detection():
    data = {
        "order_id": ["ORD_1", "ORD_2"],
        "total_price": [150.0, -25.0],
        "freight_value": [10.0, 5.0]
    }
    df = pd.DataFrame(data)
    validator = DataValidator()
    report = validator.audit(df)

    neg_issues = [i for i in report.issues if i.issue_type == "negative_value"]
    assert len(neg_issues) == 1
    assert neg_issues[0].affected_count == 1
    assert neg_issues[0].severity == "CRITICAL"


def test_missing_required_columns():
    data = {"col_x": [1, 2], "col_y": [3, 4]}
    df = pd.DataFrame(data)
    validator = DataValidator(required_columns=["order_id", "order_date", "total_price"])
    report = validator.audit(df)

    schema_issues = [i for i in report.issues if i.issue_type == "missing_columns"]
    assert len(schema_issues) == 1
    assert schema_issues[0].affected_count == 3
    assert report.is_valid_for_analytics is False
