"""
Data Analyzer: takes parsed data from Excel/CSV, uses AI to analyze it,
and returns chart specifications + insights for video generation.
"""

import json
import os
import pandas as pd
from openai import AzureOpenAI

AZURE_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-5-mini")
AZURE_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")

SYSTEM_PROMPT = """You are a senior data analyst AI. Given data from an Excel/CSV file, you must:

1. ANALYZE the data thoroughly - understand the columns, data types, distributions, and relationships
2. IDENTIFY the most interesting comparisons, trends, and patterns
3. GENERATE chart specifications with the RIGHT chart type for each analysis
4. PROVIDE specific, data-driven insights with actual numbers for voiceover narration
5. Return ONLY valid JSON in this exact format:

{
  "slides": [
    {
      "title": "Chart Title",
      "scene": "data_chart",
      "voiceover": "Natural language explanation citing specific numbers and findings...",
      "content": {
        "chart_title": "Chart Title",
        "chart_type": "bar|pie|line|horizontal_bar",
        "x_column": "column_name_for_x_axis",
        "y_column": "column_name_for_y_axis",
        "y_columns": ["col1", "col2"],
        "insights": [
          "Specific insight with number: X is 45% higher than Y",
          "Second data-driven finding"
        ]
      }
    }
  ]
}

RULES:
- Chart type selection: categorical data → bar or horizontal_bar; composition/proportions → pie; trends over time → line; comparing multiple metrics → grouped bar
- Generate 2-3 charts/slides for rich data, 1 for simple data
- EACH insight must cite specific numbers from the data (percentages, totals, averages)
- Voiceovers must be conversational and explain findings like a human analyst would
- x_column and y_column/y_columns must match ACTUAL column names from the data
- For trends, check if any column looks like dates/years
- Identify outliers, top/bottom performers, and trends
"""


def analyze_data(data_rows, max_charts=3):
    """
    Analyze parsed data (list of dicts) using AI and return chart specs.

    Returns: list of slide dicts with scene="data_chart"
    """
    df = pd.DataFrame(data_rows)

    head_str = df.head(10).to_string()
    desc = df.describe(include='all').to_string()
    dtypes = df.dtypes.to_string()
    columns = list(df.columns)
    nulls = df.isnull().sum().to_string()
    numeric_cols = list(df.select_dtypes(include='number').columns)
    cat_cols = list(df.select_dtypes(include='object').columns)

    data_summary = f"""
COLUMNS: {columns}
TYPES: {dtypes}
NUMERIC: {numeric_cols}
CATEGORICAL: {cat_cols}
NULLS: {nulls}

HEAD (first 10 rows):
{head_str}

DESCRIBE:
{desc}
"""

    client = AzureOpenAI(
        api_key=AZURE_API_KEY,
        api_version=AZURE_API_VERSION,
        azure_endpoint=AZURE_ENDPOINT
    )

    response = client.chat.completions.create(
        model=AZURE_DEPLOYMENT,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyze this data and generate chart slides. Generate at most {max_charts} charts.\n\n{data_summary}"}
        ],
        response_format={"type": "json_object"},
    )

    result = json.loads(response.choices[0].message.content)
    return result.get("slides", [])


def analyze_data_fallback(data_rows):
    """
    Fallback analysis that creates basic charts without AI.
    Used when AI is unavailable.
    """
    df = pd.DataFrame(data_rows)
    numeric_cols = list(df.select_dtypes(include='number').columns)
    cat_cols = list(df.select_dtypes(include='object').columns)
    slides = []

    if not numeric_cols:
        return slides

    if numeric_cols and cat_cols:
        col = numeric_cols[0]
        label_col = cat_cols[0]
        sorted_df = df.sort_values(col, ascending=False)
        top = sorted_df.head(10)

        slides.append({
            "title": f"{col} by {label_col}",
            "scene": "data_chart",
            "voiceover": f"This chart breaks down {col} by {label_col}. "
                         f"{top.iloc[0][label_col]} leads with {top.iloc[0][col]:,.0f}, "
                         f"while the average across all categories is {df[col].mean():,.0f}. "
                         f"Values range from {df[col].min():,.0f} to {df[col].max():,.0f}.",
            "content": {
                "chart_title": f"{col} by {label_col}",
                "chart_type": "bar",
                "x_column": label_col,
                "y_column": col,
                "data": top.to_dict('records'),
                "insights": [
                    f"Top: {top.iloc[0][label_col]} ({top.iloc[0][col]:,.0f})",
                    f"Average: {df[col].mean():,.0f}",
                    f"Range: {df[col].min():,.0f} - {df[col].max():,.0f}",
                    f"Total: {df[col].sum():,.0f}"
                ]
            }
        })

    if len(numeric_cols) >= 2 and cat_cols:
        col_a = numeric_cols[0]
        col_b = numeric_cols[1]
        label_col = cat_cols[0]

        slides.append({
            "title": f"{col_a} vs {col_b} by {label_col}",
            "scene": "data_chart",
            "voiceover": f"A line chart comparing {col_a} and {col_b} across different {label_col} categories. "
                         f"This shows how each metric varies across categories.",
            "content": {
                "chart_title": f"{col_a} vs {col_b} by {label_col}",
                "chart_type": "line",
                "x_column": label_col,
                "y_columns": [col_a, col_b],
                "data": df.head(10).to_dict('records'),
                "insights": [
                    f"Comparison of {col_a} and {col_b} by {label_col}",
                    f"Helps identify cross-metric performance patterns"
                ]
            }
        })
    elif len(numeric_cols) >= 2:
        col_a = numeric_cols[0]
        col_b = numeric_cols[1]
        slides.append({
            "title": f"{col_a} vs {col_b}",
            "scene": "bullet",
            "voiceover": f"Analysis of {col_a} compared to {col_b}. "
                         f"The average {col_a} is {df[col_a].mean():,.0f} "
                         f"and the average {col_b} is {df[col_b].mean():,.0f}.",
            "content": {
                "bullets": [
                    f"Average {col_a}: {df[col_a].mean():,.0f}",
                    f"Average {col_b}: {df[col_b].mean():,.0f}",
                    f"Total {col_a}: {df[col_a].sum():,.0f}",
                    f"Total {col_b}: {df[col_b].sum():,.0f}"
                ]
            }
        })

    return slides
