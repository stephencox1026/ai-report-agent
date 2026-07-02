"""Deterministic, pandas-backed tools. The LLM calls these; it never invents numbers."""
import json

import pandas as pd

_df_cache = {}


def load_data(path: str) -> str:
    df = pd.read_csv(path)
    _df_cache["df"] = df
    return json.dumps({
        "rows": len(df),
        "columns": list(df.columns),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "preview": df.head(3).to_dict(orient="records"),
    }, default=str)


def summary_stats(column: str) -> str:
    df = _df_cache["df"]
    s = pd.to_numeric(df[column], errors="coerce").dropna()
    return json.dumps({
        "column": column,
        "count": int(s.count()),
        "sum": float(s.sum()),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "min": float(s.min()),
        "max": float(s.max()),
        "std": float(s.std()),
    }, default=str)


def group_compare(group_by: str, value: str, agg: str = "sum") -> str:
    df = _df_cache["df"]
    df = df.copy()
    df[value] = pd.to_numeric(df[value], errors="coerce")
    grouped = df.groupby(group_by)[value].agg(agg).sort_values(ascending=False)
    return json.dumps(grouped.round(2).to_dict(), default=str)


def top_n(column: str, value: str, n: int = 5) -> str:
    df = _df_cache["df"]
    df = df.copy()
    df[value] = pd.to_numeric(df[value], errors="coerce")
    top = df.sort_values(value, ascending=False).head(n)[[column, value]]
    return json.dumps(top.to_dict(orient="records"), default=str)


# Tool registry + OpenAI schema
TOOLS = {
    "load_data": load_data,
    "summary_stats": summary_stats,
    "group_compare": group_compare,
    "top_n": top_n,
}

TOOL_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "load_data",
            "description": "Load the CSV and return its shape, columns, dtypes, and a preview.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "summary_stats",
            "description": "Count/sum/mean/median/min/max/std for one numeric column.",
            "parameters": {
                "type": "object",
                "properties": {"column": {"type": "string"}},
                "required": ["column"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "group_compare",
            "description": "Aggregate a numeric value by a category column (agg: sum/mean/count).",
            "parameters": {
                "type": "object",
                "properties": {
                    "group_by": {"type": "string"},
                    "value": {"type": "string"},
                    "agg": {"type": "string", "enum": ["sum", "mean", "count"]},
                },
                "required": ["group_by", "value"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "top_n",
            "description": "Top N rows by a numeric value, returning a label column and the value.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {"type": "string"},
                    "value": {"type": "string"},
                    "n": {"type": "integer"},
                },
                "required": ["column", "value"],
            },
        },
    },
]
