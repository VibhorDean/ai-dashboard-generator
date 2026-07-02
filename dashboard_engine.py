def generate_dashboard_plan(schema):
    measures = schema["measures"]
    categories = schema["categories"]
    dates = schema["dates"]
    flags = schema["flags"]

    plan = {
        "kpis": [],
        "filters": [],
        "charts": []
    }

    # KPI cards
    for measure in measures[:4]:
        plan["kpis"].append({
            "column": measure,
            "aggregation": "avg",
            "title": f"Average {measure}"
        })

    # Add filters from categories and flags and dates
    for col in (categories + flags)[:4]:
        plan["filters"].append({
            "column": col,
            "type": "categorical"
        })

    for col in dates[:1]:
        plan["filters"].append({
            "column": col,
            "type": "date_range"
        })

    # Category-based charts
    max_categories = min(len(categories), 3)
    max_measures = min(len(measures), 4)

    for category in categories[:max_categories]:
        for measure in measures[:max_measures]:
            plan["charts"].append({
                "type": "Bar Chart",
                "x": category,
                "y": measure,
                "group_by": None,
                "aggregation": "sum",
                "filters": [],
                "reference_lines": [],
                "sort_by": measure,
                "sort_order": "desc",
                "limit": None,
                "title": f"{measure} by {category}"
            })

    # Date trend charts
    if dates and measures:
        for measure in measures[:3]:
            plan["charts"].append({
                "type": "Line Chart",
                "x": dates[0],
                "y": measure,
                "group_by": categories[0] if categories else None,
                "aggregation": "sum",
                "filters": [],
                "reference_lines": [],
                "sort_by": measure,
                "sort_order": "desc",
                "limit": None,
                "title": f"{measure} Trend"
            })

    return plan