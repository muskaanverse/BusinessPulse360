"""
BusinessPulse 360: Plotly Theming & UI Visualization Components
Delivers enterprise SaaS data visualizations, metric cards, and charts
styled for a premium white/light-grey dashboard canvas with Royal Blue & Teal accents.
"""

from typing import Dict, Any, Optional, List
import textwrap
import re
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# Enterprise Executive Color Palette (Royal Blue & Teal Primary)
COLOR_PALETTE = [
    "#2563EB",  # Royal Blue Primary
    "#14B8A6",  # Teal Accent
    "#6366F1",  # Indigo
    "#F59E0B",  # Amber Warning
    "#10B981",  # Emerald
    "#F43F5E",  # Rose
    "#8B5CF6",  # Purple
    "#0284C7",  # Sky Blue
    "#F97316",  # Orange
    "#64748B"   # Slate Neutral
]

# Standard RFM Segment Color Mapping for Visual Consistency
RFM_SEGMENT_COLORS = {
    "Champions": "#10B981",        # Emerald Green
    "Loyal Customers": "#14B8A6",  # Teal Accent
    "Potential Loyalists": "#2563EB", # Royal Blue
    "New Customers": "#6366F1",    # Indigo
    "Promising": "#8B5CF6",        # Purple
    "At Risk": "#F59E0B",          # Amber Warning
    "Cannot Lose Them": "#EF4444", # Crimson Risk
    "Hibernating": "#94A3B8"       # Slate Neutral
}

# Standardized Enterprise Light Theme for Plotly Charts
PLOTLY_LAYOUT_DEFAULTS = dict(
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(color="#344054", family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", size=12),
    margin=dict(l=50, r=25, t=45, b=45),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        font=dict(color="#344054", size=11)
    ),
    xaxis=dict(
        gridcolor="#F2F4F7",
        zerolinecolor="#E2E8F0",
        tickfont=dict(color="#475467", size=11),
        linecolor="#E2E8F0"
    ),
    yaxis=dict(
        gridcolor="#F2F4F7",
        zerolinecolor="#E2E8F0",
        tickfont=dict(color="#475467", size=11),
        linecolor="#E2E8F0"
    ),
    hoverlabel=dict(
        bgcolor="#101828",
        font_color="#FFFFFF",
        font_size=12,
        bordercolor="#1D2939",
        font_family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"
    )
)


def clean_html(html: str) -> str:
    """
    Normalizes multiline HTML by stripping all leading and trailing whitespace
    from each line and joining them into a clean single stream.
    Prevents Streamlit / CommonMark from interpreting indented lines (4+ spaces)
    as markdown code blocks, which causes raw HTML tags like <span> to be displayed.
    """
    if not html:
        return ""
    lines = [line.strip() for line in html.strip().splitlines() if line.strip()]
    return "".join(lines)


def apply_plotly_theme(fig: go.Figure) -> go.Figure:
    """Applies standardized enterprise light styling to a Plotly figure."""
    fig.update_layout(**PLOTLY_LAYOUT_DEFAULTS)
    return fig


def render_module_header(
    title: str,
    subtitle: str,
    badge_text: Optional[str] = None
) -> str:
    """
    Renders a unified, enterprise-grade module header card.
    White surface, subtle border, royal blue left accent bar, and metadata badge.
    """
    badge_html = ""
    if badge_text:
        badge_html = (
            f'<span style="background: #EFF6FF; border: 1px solid #BFDBFE; color: #2563EB; '
            f'padding: 4px 12px; border-radius: 9999px; font-size: 11.5px; font-weight: 600; '
            f'white-space: nowrap; display: inline-flex; align-items: center; gap: 4px;">{badge_text}</span>'
        )

    raw = f"""
    <div style="background: #FFFFFF; border: 1px solid #EAECF0; border-left: 5px solid #2563EB; border-radius: 10px; padding: 18px 24px; margin-bottom: 22px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.08), 0 1px 2px -1px rgba(16, 24, 40, 0.06);">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div>
                <h1 style="color: #101828; margin: 0; font-size: 26px; font-weight: 800; letter-spacing: -0.02em; line-height: 1.2;">
                    {title}
                </h1>
                <p style="color: #475467; margin: 5px 0 0 0; font-size: 14px; font-weight: 500; line-height: 1.4;">
                    {subtitle}
                </p>
            </div>
            {badge_html}
        </div>
    </div>
    """
    return clean_html(raw)


def render_kpi_card(
    title: str,
    value: str,
    delta: Optional[str] = None,
    delta_is_positive: Optional[bool] = None,
    tooltip: Optional[str] = None
) -> str:
    """
    Renders a responsive, professional enterprise white KPI card.
    Safe against Markdown parser escaping by ensuring zero leading whitespace on any line.
    Features:
    - Pure white surface (#FFFFFF) with subtle border (#EAECF0) and soft shadow
    - Responsive dynamic typography to prevent numbers and labels from wrapping or clipping
    - High-contrast Teal (#14B8A6) for positive deltas and Rose (#EF4444) for negative deltas
    - Micro-copy definition subtitle
    """
    delta_html = ""
    if delta is not None and str(delta).strip() != "":
        if delta_is_positive is True:
            pill_bg = "rgba(20, 184, 166, 0.12)"
            pill_border = "rgba(20, 184, 166, 0.35)"
            pill_color = "#0D9488"  # Teal Positive
            arrow = "▲"
        elif delta_is_positive is False:
            pill_bg = "rgba(239, 68, 68, 0.12)"
            pill_border = "rgba(239, 68, 68, 0.35)"
            pill_color = "#DC2626"  # Rose Negative
            arrow = "▼"
        else:
            pill_bg = "rgba(100, 116, 139, 0.10)"
            pill_border = "rgba(100, 116, 139, 0.25)"
            pill_color = "#475467"  # Slate Neutral
            arrow = "•"

        delta_html = (
            f'<span style="background: {pill_bg}; border: 1px solid {pill_border}; color: {pill_color}; '
            f'font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 9999px; '
            f'display: inline-flex; align-items: center; gap: 3px; white-space: nowrap; flex-shrink: 0;">'
            f'{arrow} {delta}</span>'
        )

    tooltip_html = ""
    if tooltip:
        tooltip_html = (
            f'<div class="bp-kpi-subtext" style="color: #667085; font-size: 11px; font-weight: 500; line-height: 1.3; '
            f'margin-top: 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" '
            f'title="{tooltip}">ℹ️ {tooltip}</div>'
        )

    raw_html = (
        f'<div class="bp-kpi-card" style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 12px; '
        f'padding: 16px 18px; margin-bottom: 14px; min-height: 124px; box-sizing: border-box; '
        f'display: flex; flex-direction: column; justify-content: space-between; '
        f'box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.08), 0 1px 2px -1px rgba(16, 24, 40, 0.06);">'
        f'<div class="bp-kpi-header" style="display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 4px;">'
        f'<span class="bp-kpi-title" style="color: #475467; font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; line-height: 1.3; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; min-width: 0;">{title}</span>'
        f'{delta_html}'
        f'</div>'
        f'<div class="bp-kpi-value" style="color: #101828; font-size: clamp(20px, 1.8vw, 25px); font-weight: 800; letter-spacing: -0.02em; line-height: 1.25; margin: 4px 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{value}</div>'
        f'{tooltip_html}'
        f'</div>'
    )
    return clean_html(raw_html)


def display_kpi_card(
    title: str,
    value: str,
    delta: Optional[str] = None,
    delta_is_positive: Optional[bool] = None,
    tooltip: Optional[str] = None
):
    """Convenience helper to safely render a KPI card directly via Streamlit."""
    import streamlit as st
    card_html = render_kpi_card(
        title=title,
        value=value,
        delta=delta,
        delta_is_positive=delta_is_positive,
        tooltip=tooltip
    )
    st.markdown(card_html, unsafe_allow_html=True)


def render_alert_card(
    category: str,
    alert_id: str,
    title: str,
    severity: str,
    observed_metric: str,
    threshold: str,
    observed_fact: str,
    root_cause: str,
    action: str
) -> str:
    """Renders a structured, clean-HTML strategic business alert card with light enterprise styling."""
    sev_upper = severity.upper()
    if "HIGH" in sev_upper or "CRITICAL" in sev_upper:
        sev_color = "#DC2626"
        sev_bg = "rgba(220, 38, 38, 0.10)"
        sev_border = "#FCA5A5"
    elif "MED" in sev_upper:
        sev_color = "#D97706"
        sev_bg = "rgba(217, 119, 6, 0.10)"
        sev_border = "#FCD34D"
    else:
        sev_color = "#2563EB"
        sev_bg = "rgba(37, 99, 235, 0.10)"
        sev_border = "#BFDBFE"

    raw = f"""
    <div style="background: #FFFFFF; border-left: 5px solid {sev_color}; border-top: 1px solid #EAECF0; border-right: 1px solid #EAECF0; border-bottom: 1px solid #EAECF0; border-radius: 10px; padding: 18px 22px; margin-bottom: 16px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.08);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; flex-wrap: wrap; gap: 8px;">
            <div>
                <span style="color: #64748B; font-size: 11px; text-transform: uppercase; font-weight: 700; letter-spacing: 0.05em;">{category} • {alert_id}</span>
                <h3 style="color: #101828; margin: 4px 0 0 0; font-size: 17px; font-weight: 700;">{title}</h3>
            </div>
            <span style="background: {sev_bg}; border: 1px solid {sev_border}; color: {sev_color}; padding: 3px 12px; border-radius: 9999px; font-size: 11px; font-weight: 700; text-transform: uppercase;">
                {severity} PRIORITY
            </span>
        </div>
        <div style="display: flex; gap: 20px; background: #F8FAFC; border: 1px solid #EAECF0; padding: 10px 14px; border-radius: 6px; margin: 12px 0; flex-wrap: wrap;">
            <div><strong style="color: #475467; font-size: 12px;">Observed Metric:</strong> <span style="color: #2563EB; font-weight: 700; font-size: 13px;">{observed_metric}</span></div>
            <div><strong style="color: #475467; font-size: 12px;">Target Threshold:</strong> <span style="color: #344054; font-size: 13px;">{threshold}</span></div>
        </div>
        <div style="margin: 10px 0; font-size: 13px; line-height: 1.6;">
            <p style="margin: 4px 0; color: #1E293B;"><strong style="color: #2563EB;">🔍 Observed Fact:</strong> {observed_fact}</p>
            <p style="margin: 4px 0; color: #475467;"><strong style="color: #D97706;">🧠 Possible Root Cause:</strong> {root_cause}</p>
        </div>
        <div style="background: rgba(20, 184, 166, 0.08); border: 1px solid rgba(20, 184, 166, 0.3); border-radius: 6px; padding: 10px 14px; margin-top: 10px;">
            <strong style="color: #0D9488; font-size: 13px;">🚀 Recommended Business Action:</strong>
            <div style="color: #134E4A; font-size: 13px; margin-top: 2px;">{action}</div>
        </div>
    </div>
    """
    return clean_html(raw)


def create_line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    line_color: str = "#2563EB",
    moving_avg_col: Optional[str] = None
) -> go.Figure:
    """Generates an enterprise-styled line chart with clean contrast and optional moving average overlay."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df[x],
        y=df[y],
        mode="lines+markers",
        name="Value",
        line=dict(color=line_color, width=2.5),
        marker=dict(size=5, color=line_color)
    ))

    if moving_avg_col and moving_avg_col in df.columns:
        fig.add_trace(go.Scatter(
            x=df[x],
            y=df[moving_avg_col],
            mode="lines",
            name="7-Day Moving Avg",
            line=dict(color="#F59E0B", width=2, dash="dash")
        ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#101828", family="Inter, sans-serif")),
        **PLOTLY_LAYOUT_DEFAULTS
    )
    return fig


def create_bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    orientation: str = "v",
    color: Optional[str] = None,
    color_scale: Optional[List[str]] = None
) -> go.Figure:
    """Generates an enterprise-styled bar chart with clean hover tooltips."""
    fig = px.bar(
        df,
        x=x,
        y=y,
        title=title,
        orientation=orientation,
        color=color,
        color_discrete_sequence=color_scale or COLOR_PALETTE
    )
    apply_plotly_theme(fig)
    fig.update_layout(title=dict(text=title, font=dict(size=14, color="#101828", family="Inter, sans-serif")))
    return fig


def create_pie_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str,
    hole: float = 0.55,
    color_discrete_map: Optional[Dict[str, str]] = None
) -> go.Figure:
    """Generates a modern donut/pie chart with clean text positioning."""
    fig = px.pie(
        df,
        names=names,
        values=values,
        title=title,
        hole=hole,
        color=names if color_discrete_map else None,
        color_discrete_map=color_discrete_map,
        color_discrete_sequence=COLOR_PALETTE if not color_discrete_map else None
    )
    apply_plotly_theme(fig)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(title=dict(text=title, font=dict(size=14, color="#101828", family="Inter, sans-serif")))
    return fig
