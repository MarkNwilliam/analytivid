"""
Data Analysis Agent — dedicated analysis pipeline with its own context window.
Stage 1 of the two-stage data video pipeline.

Input: raw data rows (list of dicts from CSV/Excel)
Output: structured insights JSON (metrics, trends, chart specs, recommendations)
"""

import json
import os
import pandas as pd
from openai import AzureOpenAI

AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-5-mini")
AZURE_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")

DATA_AGENT_PROMPT = """You are a senior data analyst. You receive a statistical summary of a dataset and must produce a structured analysis.

OUTPUT FORMAT (return ONLY valid JSON):
{
  "title": "Analysis title derived from the data",
  "summary": "2-3 paragraph executive summary of the dataset. What is this data about? What are the key stories it tells? Write like a analyst presenting to leadership — clear, specific, citing numbers.",
  "key_metrics": [
    {"label": "Metric Name", "value": "formatted value", "context": "brief context for this metric"}
  ],
  "insights": [
    {
      "title": "Insight Title",
      "finding": "Specific finding with numbers",
      "significance": "Why this matters"
    }
  ],
  "chart_specs": [
    {
      "title": "Chart Title",
      "chart_type": "bar|pie|line|horizontal_bar",
      "x_column": "actual_column_name",
      "y_column": "actual_column_name",
      "y_columns": ["col1", "col2"],
      "description": "What this chart shows"
    }
  ],
  "comparisons": [
    {
      "title": "Comparison Title",
      "items": ["Item A: value", "Item B: value"],
      "winner": "which is better/higher and why"
    }
  ],
  "recommendations": [
    "Actionable recommendation based on the data"
  ]
}

ANALYSIS RULES:
1. Every insight must cite SPECIFIC numbers from the data — no vague statements.
2. Identify top/bottom performers, outliers, trends, and patterns.
3. If columns look like time series, identify growth rates and direction.
4. Generate 2-4 chart specs with the RIGHT chart type:
   - Categorical comparison → bar or horizontal_bar
   - Composition/proportions → pie
   - Trends over time → line
   - Multiple metrics → line with y_columns
5. Comparisons should highlight the most interesting contrasts in the data.
6. Recommendations must be data-driven and actionable.
7. Write the summary like a human analyst — use analogies, connect findings, tell a story.
8. x_column and y_column must match ACTUAL column names from the data.
"""


def build_data_summary(data_rows):
    """Build a statistical summary string from raw data rows."""
    df = pd.DataFrame(data_rows)

    head_str = df.head(15).to_string()
    desc = df.describe(include='all').to_string()
    dtypes = df.dtypes.to_string()
    columns = list(df.columns)
    nulls = df.isnull().sum().to_string()
    numeric_cols = list(df.select_dtypes(include='number').columns)
    cat_cols = list(df.select_dtypes(include='object').columns)
    n_rows = len(df)

    # Add correlation matrix for numeric data
    corr_str = ""
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        corr_str = f"\n\nCORRELATION MATRIX:\n{corr.to_string()}"

    # Add value counts for categorical columns (top 5 each)
    val_counts = ""
    for col in cat_cols[:3]:
        vc = df[col].value_counts().head(5)
        val_counts += f"\n{col} value counts:\n{vc.to_string()}\n"

    summary = f"""DATASET: {n_rows} rows, {len(columns)} columns
COLUMNS: {columns}
TYPES: {dtypes}
NUMERIC COLUMNS: {numeric_cols}
CATEGORICAL COLUMNS: {cat_cols}
NULLS: {nulls}

HEAD (first 15 rows):
{head_str}

STATISTICAL DESCRIPTION:
{desc}
{corr_str}
{val_counts}"""

    return summary


def analyze_dataset(data_rows, title="", context=""):
    """
    Stage 1: Analyze data and produce structured insights.

    Args:
        data_rows: list of dicts (each dict = one row, keys = column names)
        title: optional title for the analysis
        context: optional additional context about the data

    Returns:
        dict with keys: title, summary, key_metrics, insights, chart_specs, comparisons, recommendations
    """
    data_summary = build_data_summary(data_rows)

    user_prompt = f"Analyze this dataset and produce a structured analysis.\n\n{data_summary}"
    if title:
        user_prompt = f"Dataset title: {title}\n{user_prompt}"
    if context:
        user_prompt = f"Additional context: {context}\n{user_prompt}"

    client = AzureOpenAI(
        api_key=AZURE_API_KEY,
        api_version=AZURE_API_VERSION,
        azure_endpoint=AZURE_ENDPOINT
    )

    response = client.chat.completions.create(
        model=AZURE_DEPLOYMENT,
        messages=[
            {"role": "system", "content": DATA_AGENT_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"},
    )

    result = json.loads(response.choices[0].message.content)
    return result


def analyze_dataset_fallback(data_rows, title=""):
    """
    Fallback analysis without AI — produces basic insights from pandas.
    Used when AI is unavailable.
    """
    df = pd.DataFrame(data_rows)
    numeric_cols = list(df.select_dtypes(include='number').columns)
    cat_cols = list(df.select_dtypes(include='object').columns)
    n_rows = len(df)

    key_metrics = []
    insights = []
    chart_specs = []
    comparisons = []

    # Key metrics from numeric columns
    for col in numeric_cols[:4]:
        key_metrics.append({
            "label": f"Total {col}",
            "value": f"{df[col].sum():,.0f}",
            "context": f"across {n_rows} rows"
        })
        key_metrics.append({
            "label": f"Avg {col}",
            "value": f"{df[col].mean():,.1f}",
            "context": f"range: {df[col].min():,.0f} - {df[col].max():,.0f}"
        })

    # Basic insights
    if numeric_cols and cat_cols:
        top_cat = df.groupby(cat_cols[0])[numeric_cols[0]].sum().idxmax()
        top_val = df.groupby(cat_cols[0])[numeric_cols[0]].sum().max()
        insights.append({
            "title": f"Top {cat_cols[0]}",
            "finding": f"{top_cat} leads with {top_val:,.0f} {numeric_cols[0]}",
            "significance": f"This represents the highest {numeric_cols[0]} in the dataset"
        })

    if len(numeric_cols) >= 2:
        corr = df[numeric_cols[0]].corr(df[numeric_cols[1]])
        insights.append({
            "title": f"Correlation: {numeric_cols[0]} vs {numeric_cols[1]}",
            "finding": f"Correlation coefficient: {corr:.2f}",
            "significance": "Strong positive" if corr > 0.5 else "Strong negative" if corr < -0.5 else "Weak correlation"
        })

    # Chart specs
    if numeric_cols and cat_cols:
        chart_specs.append({
            "title": f"{numeric_cols[0]} by {cat_cols[0]}",
            "chart_type": "bar",
            "x_column": cat_cols[0],
            "y_column": numeric_cols[0],
            "description": f"Breakdown of {numeric_cols[0]} across {cat_cols[0]} categories"
        })

    if len(numeric_cols) >= 2:
        chart_specs.append({
            "title": f"{numeric_cols[0]} vs {numeric_cols[1]}",
            "chart_type": "line" if cat_cols else "bar",
            "x_column": cat_cols[0] if cat_cols else numeric_cols[0],
            "y_columns": numeric_cols[:2],
            "description": f"Comparison of {numeric_cols[0]} and {numeric_cols[1]}"
        })

    # Comparisons
    if cat_cols and numeric_cols:
        top5 = df.groupby(cat_cols[0])[numeric_cols[0]].sum().nlargest(5)
        comparisons.append({
            "title": f"Top 5 {cat_cols[0]} by {numeric_cols[0]}",
            "items": [f"{name}: {val:,.0f}" for name, val in top5.items()],
            "winner": f"{top5.index[0]} leads with {top5.iloc[0]:,.0f}"
        })

    # Recommendations
    recommendations = []
    if numeric_cols:
        recommendations.append(f"Focus on optimizing {numeric_cols[0]} — current average is {df[numeric_cols[0]].mean():,.1f}")
    if cat_cols and numeric_cols:
        recommendations.append(f"Investigate why {top_cat if 'top_cat' in dir() else 'top category'} outperforms others in {numeric_cols[0]}")

    return {
        "title": title or f"Analysis of {n_rows} rows, {len(df.columns)} columns",
        "summary": f"Dataset contains {n_rows} rows across {len(df.columns)} columns. "
                   f"Numeric columns: {', '.join(numeric_cols[:4])}. "
                   f"Categorical columns: {', '.join(cat_cols[:3])}. "
                   f"Key finding: data shows variation across categories with {len(insights)} notable insights identified.",
        "key_metrics": key_metrics[:6],
        "insights": insights,
        "chart_specs": chart_specs[:3],
        "comparisons": comparisons,
        "recommendations": recommendations[:3]
    }
