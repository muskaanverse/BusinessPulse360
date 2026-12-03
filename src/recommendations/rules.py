"""
BusinessPulse 360: Business Rules & Alert Models
Defines structured alerts, severity levels, and business thresholds.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any


class AlertSeverity(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    POSITIVE = "POSITIVE"


class AlertCategory(str, Enum):
    REVENUE = "Revenue & Sales"
    CUSTOMER = "Customer & Retention"
    OPERATIONS = "Operations & Delivery"
    CATALOG = "Products & Catalog"
    SUPPLY_CHAIN = "Sellers & Suppliers"


@dataclass
class BusinessAlert:
    id: str
    title: str
    severity: AlertSeverity
    category: AlertCategory
    observed_metric: str
    threshold: str
    observed_fact: str
    possible_explanation: str
    recommended_action: str
    supporting_metric_value: float
    supporting_metric_name: str
