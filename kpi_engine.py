def classify_column(column_name):
    name = column_name.lower()

    if "id" in name or name.endswith("_id"):
        return "identifier"

    if "date" in name or "time" in name or "dt" in name:
        return "date"

    if "name" in name:
        return "label"

    category_keywords = [
        "department",
        "region",
        "category",
        "segment",
        "group",
        "team",
        "company",
        "location",
        "city",
        "state"
    ]

    for keyword in category_keywords:
        if keyword in name:
            return "category"

    return "measure"


def get_valid_kpis(numeric_cols):
    valid_kpis = []

    for col in numeric_cols:
        if classify_column(col) != "identifier":
            valid_kpis.append(col)

    return valid_kpis


def get_id_columns(columns):
    return [col for col in columns if classify_column(col) == "identifier"]

def generate_kpi_suggestions(df, valid_kpis):

    suggestions = []

    row_count = len(df)

    suggestions.append(
        {
            "title": "Total Records",
            "value": row_count
        }
    )

    for col in valid_kpis:

        suggestions.append(
            {
                "title": f"Average {col}",
                "value": round(df[col].mean(), 2)
            }
        )

    return suggestions

def get_recommended_categories(categorical_cols):
    recommended = []

    for col in categorical_cols:
        role = classify_column(col)

        if role == "category":
            recommended.append(col)

    if not recommended:
        recommended = categorical_cols

    return recommended