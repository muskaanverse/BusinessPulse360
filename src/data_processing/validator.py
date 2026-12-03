"""
BusinessPulse 360: Data Quality & Validation Engine
Audits uploaded tabular data (CSV/Excel) for anomalies, missingness, duplicates,
type inconsistencies, and schema readiness.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np


@dataclass
class ValidationIssue:
    column: str
    issue_type: str  # 'missing', 'duplicate', 'invalid_date', 'negative_value', 'type_mismatch'
    severity: str    # 'CRITICAL', 'WARNING', 'INFO'
    affected_count: int
    percentage: float
    description: str


@dataclass
class ValidationReport:
    total_rows: int
    total_columns: int
    duplicate_rows: int
    missing_value_cells: int
    quality_score: float  # 0 to 100
    is_valid_for_analytics: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    column_stats: Dict[str, Dict[str, Any]] = field(default_factory=dict)


class DataValidator:
    """
    Validates business datasets before ingestion.
    """

    def __init__(self, required_columns: Optional[List[str]] = None):
        self.required_columns = required_columns or []

    def audit(self, df: pd.DataFrame) -> ValidationReport:
        if df is None or df.empty:
            return ValidationReport(
                total_rows=0,
                total_columns=0,
                duplicate_rows=0,
                missing_value_cells=0,
                quality_score=0.0,
                is_valid_for_analytics=False,
                issues=[ValidationIssue(
                    column="ALL",
                    issue_type="empty_dataset",
                    severity="CRITICAL",
                    affected_count=0,
                    percentage=100.0,
                    description="The uploaded dataset contains zero rows or is unreadable."
                )]
            )

        total_rows, total_cols = df.shape
        issues: List[ValidationIssue] = []
        column_stats: Dict[str, Dict[str, Any]] = {}

        # 1. Missing columns check
        missing_required = [col for col in self.required_columns if col not in df.columns]
        if missing_required:
            issues.append(ValidationIssue(
                column="SCHEMA",
                issue_type="missing_columns",
                severity="CRITICAL",
                affected_count=len(missing_required),
                percentage=round((len(missing_required) / max(len(self.required_columns), 1)) * 100, 1),
                description=f"Missing essential business columns: {', '.join(missing_required)}"
            ))

        # 2. Duplicate rows check
        dup_count = int(df.duplicated().sum())
        dup_pct = round((dup_count / total_rows) * 100, 2)
        if dup_count > 0:
            issues.append(ValidationIssue(
                column="ALL",
                issue_type="duplicate",
                severity="WARNING" if dup_pct < 10.0 else "CRITICAL",
                affected_count=dup_count,
                percentage=dup_pct,
                description=f"Found {dup_count} ({dup_pct}%) completely identical duplicate rows."
            ))

        # 3. Column-by-column inspection
        total_cells = total_rows * total_cols
        total_missing_cells = 0

        for col in df.columns:
            null_count = int(df[col].isna().sum())
            total_missing_cells += null_count
            null_pct = round((null_count / total_rows) * 100, 2)

            col_stat = {
                "dtype": str(df[col].dtype),
                "null_count": null_count,
                "null_pct": null_pct,
                "unique_values": int(df[col].nunique(dropna=True))
            }

            if null_count > 0:
                is_key = any(k in col.lower() for k in ["id", "code", "key"])
                severity = "CRITICAL" if (is_key or null_pct > 25.0) else "WARNING"
                issues.append(ValidationIssue(
                    column=col,
                    issue_type="missing",
                    severity=severity,
                    affected_count=null_count,
                    percentage=null_pct,
                    description=f"Column '{col}' has {null_count} ({null_pct}%) missing/empty values."
                ))

            # Numeric value validation (e.g. negative prices or negative order value)
            if pd.api.types.is_numeric_dtype(df[col]):
                col_stat["min"] = float(df[col].min()) if not df[col].empty else 0.0
                col_stat["max"] = float(df[col].max()) if not df[col].empty else 0.0
                col_stat["mean"] = float(df[col].mean()) if not df[col].empty else 0.0

                if any(term in col.lower() for term in ["price", "value", "amount", "revenue", "cost", "freight"]):
                    neg_count = int((df[col] < 0).sum())
                    if neg_count > 0:
                        neg_pct = round((neg_count / total_rows) * 100, 2)
                        issues.append(ValidationIssue(
                            column=col,
                            issue_type="negative_value",
                            severity="CRITICAL",
                            affected_count=neg_count,
                            percentage=neg_pct,
                            description=f"Financial column '{col}' has {neg_count} negative numbers, which can distort revenue metrics."
                        ))

            # Date column parsing check
            if any(term in col.lower() for term in ["date", "time", "timestamp"]):
                try:
                    converted = pd.to_datetime(df[col], errors="coerce")
                    invalid_date_count = int(converted.isna().sum() - null_count)
                    if invalid_date_count > 0:
                        inv_pct = round((invalid_date_count / total_rows) * 100, 2)
                        issues.append(ValidationIssue(
                            column=col,
                            issue_type="invalid_date",
                            severity="CRITICAL",
                            affected_count=invalid_date_count,
                            percentage=inv_pct,
                            description=f"Date field '{col}' contains {invalid_date_count} unparseable timestamps."
                        ))
                except Exception:
                    pass

            column_stats[col] = col_stat

        # 4. Compute composite Data Quality Score (0 to 100)
        # Deduct penalties for duplicates, nulls, and critical schema issues
        cell_null_penalty = min(35.0, (total_missing_cells / max(total_cells, 1)) * 100.0 * 1.5)
        duplicate_penalty = min(25.0, (dup_count / total_rows) * 100.0 * 2.0)
        critical_issues = sum(1 for iss in issues if iss.severity == "CRITICAL")
        critical_penalty = min(40.0, critical_issues * 10.0)

        quality_score = max(0.0, round(100.0 - cell_null_penalty - duplicate_penalty - critical_penalty, 1))
        is_valid = critical_issues == 0 and quality_score >= 60.0

        return ValidationReport(
            total_rows=total_rows,
            total_columns=total_cols,
            duplicate_rows=dup_count,
            missing_value_cells=total_missing_cells,
            quality_score=quality_score,
            is_valid_for_analytics=is_valid,
            issues=issues,
            column_stats=column_stats
        )
