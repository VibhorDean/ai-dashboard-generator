import json
import os
import re

from dotenv import load_dotenv
from google import genai

from rag_engine import retrieve_knowledge

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def clean_json_response(text):
    text = text.strip()

    text = re.sub(r"^```json", "", text)
    text = re.sub(r"^```", "", text)
    text = re.sub(r"```$", "", text)

    return text.strip()


def process_dashboard_command(command, schema, dashboard_plan):
    rag_query = f"""
User request:
{command}

Available measures:
{schema["measures"]}

Available categories:
{schema["categories"]}

Available dates:
{schema["dates"]}

Available flags:
{schema["flags"]}
"""

    retrieved_rules = retrieve_knowledge(rag_query)

    prompt = f"""
You are an AI dashboard JSON editor.

Your job:
Modify the dashboard_plan JSON according to the user request.

Use the retrieved RAG rules only if they are relevant.

Retrieved RAG rules:
{retrieved_rules}

User request:
{command}

Schema:
{json.dumps(schema, indent=2)}

Current dashboard_plan:
{json.dumps(dashboard_plan, indent=2)}

Available Filter Columns:

Categorical Columns:
{schema["categories"]}
Flag Columns:
{schema["flags"]}
Date Columns:
{schema["dates"]}

Important rules:
- Return ONLY valid JSON.
- Do not use markdown.
- Do not explain.
- Keep the same keys: kpis, filters, charts.
- Never invent columns.
- Only use columns that exist in the schema.
- Never change the dashboard_plan structure.
- Modify only what the user requested.
- If the request is impossible or unclear, return the original dashboard_plan unchanged.

CRITICAL:

Do not modify any KPI, filter, or chart that is not directly related to the user request.

If the user requests a change to a single chart:
- modify only that chart
- leave all other charts unchanged

If the user requests a filter change:
- modify only filters
- leave charts and KPIs unchanged

If the user requests a KPI change:
- modify only KPIs
- leave charts and filters unchanged

Never add new KPIs, filters, or charts unless the user explicitly asks for them.

Preserve all existing dashboard objects exactly as they are unless they are the target of the requested modification.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    raw_text = response.text
    print("GEMINI RAW RESPONSE:")
    print(raw_text)

    try:
        cleaned = clean_json_response(raw_text)
        updated_plan = json.loads(cleaned)
        updated_plan, warnings = validate_dashboard_plan(
            updated_plan,
            schema,
            return_warnings=True
        )
        if updated_plan == dashboard_plan:
            warnings.append(
                "No dashboard changes were made. The request may be unclear or may reference columns/values that do not exist."
            )
        return updated_plan, warnings

    except Exception as error:
        print("JSON PARSE ERROR:", error)
        return dashboard_plan, [f"AI response could not be parsed: {error}"]


def validate_chart_filters(filters, schema):
    warnings = []
    clean_filters = []

    category_values = schema.get("category_values", {})

    valid_columns = (
        schema["measures"]
        + schema["categories"]
        + schema["dates"]
        + schema["flags"]
        + schema.get("labels", [])
        + schema.get("identifiers", [])
    )
    valid_operators = [
        "=",
        "==",
        "eq",
        "!=",
        "<>",
        "ne",
        ">",
        "<",
        ">=",
        "<=",
        "gt",
        "lt",
        "gte",
        "lte",
        "contains",
        "in",
        "not in"
    ]
    for f in filters:
        if not isinstance(f, dict):
            continue
        column = f.get("column")
        operator = f.get("operator")
        value = f.get("value")
        if column not in valid_columns:
            warnings.append(
                f"Filter column '{column}' does not exist in the dataset."
            )
            continue
        if operator not in valid_operators:
            warnings.append(
                f"Unsupported filter operator '{operator}' for column '{column}'."
            )
            continue
        if column in category_values:
            valid_values = [
                str(v).strip().lower()
                for v in category_values[column]
            ]
            if operator in ["=", "==", "eq", "!=", "<>", "ne"]:
                requested = str(value).strip().lower()
                if requested not in valid_values:
                    warnings.append(
                        f"'{value}' is not a valid value for '{column}'."
                    )
            elif operator in ["in", "not in"]:
                if not isinstance(value, list):
                    warnings.append(
                        f"Filter value for '{column}' should be a list."
                    )
                    continue
                invalid_values = [
                    v for v in value
                    if str(v).strip().lower() not in valid_values
                ]

                if invalid_values:
                    warnings.append(
                        f"Invalid values for '{column}': {invalid_values}."
                    )
        clean_filters.append(f)

    return clean_filters, warnings


def validate_dashboard_plan(plan, schema, return_warnings=False):
    warnings = []
    valid_filter_columns = (
        schema["categories"]
        + schema["flags"]
        + schema["dates"]
    )

    valid_chart_types = [
        "Bar Chart",
        "Pie Chart",
        "Line Chart",
        "Scatter Plot"
    ]

    valid_aggregations = [
        "sum",
        "avg",
        "count",
        "count_distinct",
        "row_count",
        "min",
        "max",
        "median"
    ]

    all_valid_columns = (
        schema["measures"]
        + schema["categories"]
        + schema["dates"]
        + schema["flags"]
        + schema.get("labels", [])
        + schema.get("identifiers", [])
    )

    clean_filters = []

    for filter_item in plan.get("filters", []):
        if not isinstance(filter_item, dict):
            continue

        column = filter_item.get("column")

        if column not in valid_filter_columns:
            continue

        if column in schema["dates"]:
            filter_type = "date_range"
        else:
            filter_type = "categorical"

        clean_filters.append({
            "column": column,
            "type": filter_type
        })

    plan["filters"] = clean_filters

    clean_charts = []

    for chart in plan.get("charts", []):
        if not isinstance(chart, dict):
            continue

        if "category" in chart and "x" not in chart:
            chart["x"] = chart.pop("category")

        if "value" in chart and "y" not in chart:
            chart["y"] = chart.pop("value")

        chart.setdefault("type", "Bar Chart")
        chart.setdefault("x", None)
        chart.setdefault("y", None)
        chart.setdefault("group_by", None)
        chart.setdefault("aggregation", "sum")
        chart.setdefault("filters", [])
        chart.setdefault("reference_lines", [])
        chart.setdefault("title", "Chart")

        chart.setdefault("sort_by", chart.get("y"))
        chart.setdefault("sort_order", "desc")
        chart.setdefault("limit", None)

        if chart["type"] not in valid_chart_types:
            chart["type"] = "Bar Chart"

        if chart["aggregation"] not in valid_aggregations:
            chart["aggregation"] = "sum"

        if chart["x"] not in all_valid_columns:
            chart["x"] = None

        if chart["y"] not in all_valid_columns:
            chart["y"] = None

        if chart["group_by"] not in all_valid_columns:
            chart["group_by"] = None

        if not isinstance(chart["filters"], list):
            chart["filters"] = []
        chart["filters"], filter_warnings = validate_chart_filters(
            chart["filters"],
            schema
        )
        warnings.extend(filter_warnings)

        if not isinstance(chart["reference_lines"], list):
            chart["reference_lines"] = []

        valid_reference_types = [
            "average",
            "max",
            "min",
            "target",
            "benchmark",
            "goal",
            "threshold",
            "baseline"
        ]

        clean_reference_lines = []

        for ref in chart["reference_lines"]:
            if not isinstance(ref, dict):
                continue

            ref_type = ref.get("type")

            if ref_type not in valid_reference_types:
                continue

            value = ref.get("value")
            label = ref.get("label")

            if label is None:
                label = ref_type.title()

            clean_reference_lines.append({
                "type": ref_type,
                "value": value,
                "label": label
            })

        chart["reference_lines"] = clean_reference_lines

        if chart["sort_by"] not in all_valid_columns:
            chart["sort_by"] = chart["y"]

        if chart["sort_order"] not in ["asc", "desc"]:
            chart["sort_order"] = "desc"

        if chart["limit"] is not None:
            try:
                chart["limit"] = int(chart["limit"])
            except (ValueError, TypeError):
                chart["limit"] = None

            if chart["limit"] <= 0:
                chart["limit"] = None

        clean_charts.append(chart)

    plan["charts"] = clean_charts

    if return_warnings:
        return plan, warnings

    return plan