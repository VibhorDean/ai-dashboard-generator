import pandas as pd


def analyze_schema(df):
    schema = {
        "identifiers": [],
        "dates": [],
        "labels": [],
        "categories": [],
        "measures": [],
        "flags": [],
        "category_values": {}
    }

    row_count = len(df)

    date_keywords = [
        "date",
        "dt",
        "time",
        "day",
        "month",
        "year"
    ]

    for col in df.columns:
        series = df[col]
        col_lower = col.lower()

        unique_count = series.nunique(dropna=True)
        unique_ratio = unique_count / row_count if row_count > 0 else 0

        # Date detection only if column name looks date-like
        looks_like_date = any(
            keyword in col_lower
            for keyword in date_keywords
        )

        if looks_like_date:
            converted_date = pd.to_datetime(
                series,
                errors="coerce"
            )

            if converted_date.notna().sum() > row_count * 0.7:
                schema["dates"].append(col)
                continue

        # Boolean / flag detection
        values = set(
            series.dropna()
            .astype(str)
            .str.lower()
            .unique()
        )

        flag_values = {
            "yes",
            "no",
            "true",
            "false",
            "0",
            "1",
            "enabled",
            "disabled"
        }

        if len(values) <= 3 and values.issubset(flag_values):
            schema["flags"].append(col)
            continue

        # Numeric columns
        if pd.api.types.is_numeric_dtype(series):
            if "id" in col_lower or col_lower.endswith("_id"):
                schema["identifiers"].append(col)
            else:
                schema["measures"].append(col)
            continue

        # Text columns
        if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
            if (
                    "id" in col_lower
                    or col_lower.endswith("_id")
                    or col_lower == "id"
            ):
                schema["identifiers"].append(col)
            elif unique_ratio > 0.8:
                schema["labels"].append(col)
            else:
                schema["categories"].append(col)
                schema["category_values"][col] = sorted(
                    series.dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )
            continue

    return schema


def generate_chart_recommendations(schema):
    recommendations = []

    categories = schema["categories"]
    measures = schema["measures"]

    for category in categories:
        for measure in measures[:3]:
            recommendations.append({
                "category": category,
                "measure": measure,
                "chart_type": "Bar Chart",
                "title": f"{measure} by {category}"
            })

    return recommendations