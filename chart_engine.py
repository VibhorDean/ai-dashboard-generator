import pandas as pd
import plotly.express as px


def apply_aggregation(df, x, y, aggregation):
    if aggregation == "avg":
        return df.groupby(x)[y].mean().reset_index()
    elif aggregation == "count":
        return df.groupby(x)[y].count().reset_index()
    elif aggregation == "min":
        return df.groupby(x)[y].min().reset_index()
    elif aggregation == "max":
        return df.groupby(x)[y].max().reset_index()
    elif aggregation == "median":
        return df.groupby(x)[y].median().reset_index()
    else:
        return df.groupby(x)[y].sum().reset_index()


def apply_sort_and_limit(df, sort_by, sort_order, limit):
    warning = None

    if sort_by not in df.columns:
        return df, warning

    ascending = sort_order == "asc"

    df = df.sort_values(by=sort_by, ascending=ascending)

    if limit is not None:
        try:
            limit = int(limit)

            if limit > len(df):
                warning = f"Requested Top {limit}, but only {len(df)} categories exist."

            if limit > 0:
                df = df.head(limit)

        except (ValueError, TypeError):
            pass

    return df, warning


def add_reference_lines(fig, source_df, y, reference_lines):
    if not reference_lines:
        return fig

    if y not in source_df.columns:
        return fig

    for ref in reference_lines:
        ref_type = ref.get("type")
        label = ref.get("label", ref_type)
        value = ref.get("value")

        if ref_type == "average":
            value = source_df[y].mean()
            label = label or "Average"

        elif ref_type == "max":
            value = source_df[y].max()
            label = label or "Max"

        elif ref_type == "min":
            value = source_df[y].min()
            label = label or "Min"

        elif ref_type in ["target", "benchmark", "goal", "threshold", "baseline"]:
            if value is None:
                continue

        else:
            continue

        fig.add_hline(
            y=value,
            line_dash="dash",
            annotation_text=f"{label}: {round(value, 2)}",
            annotation_position="top left"
        )

    return fig

def apply_chart_filters(df, filters):
    warnings = []

    if not filters:
        return df, warnings

    filtered_df = df.copy()

    for f in filters:
        column = f.get("column")
        operator = f.get("operator")
        value = f.get("value")

        if column not in filtered_df.columns:
            continue

        try:
            if operator in ["=", "==", "eq"]:
                requested = str(value).strip().lower()

                valid_values = (
                    filtered_df[column]
                    .dropna()
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .unique()
                )

                if requested not in valid_values:
                    warnings.append(
                        f"'{value}' is not a valid value for '{column}'."
                    )
                    continue

                if pd.api.types.is_string_dtype(filtered_df[column]):
                    filtered_df = filtered_df[
                        filtered_df[column]
                        .astype(str)
                        .str.strip()
                        .str.lower()
                        == requested
                        ]
                else:
                    filtered_df = filtered_df[
                        filtered_df[column] == value
                        ]


            elif operator in ["!=", "<>", "ne"]:
                requested = str(value).strip().lower()

                if pd.api.types.is_string_dtype(filtered_df[column]):
                    filtered_df = filtered_df[
                        filtered_df[column]
                        .astype(str)
                        .str.strip()
                        .str.lower()
                        != requested
                        ]
                else:
                    filtered_df = filtered_df[
                        filtered_df[column] != value
                        ]

            elif operator in [">", "gt"]:
                filtered_df = filtered_df[
                    filtered_df[column] > value
                ]

            elif operator in ["<", "lt"]:
                filtered_df = filtered_df[
                    filtered_df[column] < value
                ]

            elif operator in [">=", "gte"]:
                filtered_df = filtered_df[
                    filtered_df[column] >= value
                ]

            elif operator in ["<=", "lte"]:
                filtered_df = filtered_df[
                    filtered_df[column] <= value
                ]



            elif operator == "contains":
                requested = str(value).strip()
                mask = (
                    filtered_df[column]
                    .astype(str)
                    .str.strip()
                    .str.contains(
                        requested,
                        case=False,
                        na=False
                    )
                )
                if not mask.any():
                    warnings.append(
                        f"No '{column}' values contain '{value}'."
                    )
                filtered_df = filtered_df[mask]

        except (TypeError, ValueError):
            continue

    if filtered_df.empty:
        warnings.append("No records matched the requested filter combination.")
    return filtered_df, warnings

def create_chart(df, chart):
    chart_type = chart.get("type", "Bar Chart")
    x = chart.get("x")
    y = chart.get("y")
    aggregation = chart.get("aggregation", "sum")
    group_by = chart.get("group_by")
    reference_lines = chart.get("reference_lines", [])
    chart_filters = chart.get("filters", [])

    sort_by = chart.get("sort_by", y)
    sort_order = chart.get("sort_order", "desc")
    limit = chart.get("limit")

    if not x or not y:
        return px.scatter(title="Invalid chart configuration")

    if x not in df.columns or y not in df.columns:
        return px.scatter(title="Invalid chart columns")

    df, filter_warnings = apply_chart_filters(df, chart_filters)

    if df.empty:
        title = chart.get("title", f"{y} by {x}")

        if filter_warnings:
            title += f" ({' | '.join(filter_warnings)})"

        fig = px.bar(title=title)
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)

        fig.add_annotation(
            text="No data available",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
            font=dict(size=18)
        )

        return fig

    base_title = chart.get("title", f"{y} by {x}")

    warnings = filter_warnings.copy()

    def update_title(extra_warning=None):
        all_warnings = warnings.copy()

        if extra_warning:
            all_warnings.append(extra_warning)

        if all_warnings:
            return f"{base_title} ({' | '.join(all_warnings)})"

        return base_title

    if chart_type == "Line Chart":
        temp_df = df.copy()
        converted_dates = pd.to_datetime(temp_df[x], errors="coerce")

        if converted_dates.notna().sum() > len(temp_df) * 0.7:
            temp_df[x] = converted_dates
            temp_df = temp_df.dropna(subset=[x])

            if group_by and group_by in temp_df.columns:
                trend_df = (
                    temp_df
                    .groupby([x, group_by])[y]
                    .sum()
                    .reset_index()
                    .sort_values(by=x)
                )
                title = update_title()
                fig = px.line(
                    trend_df,
                    x=x,
                    y=y,
                    color=group_by,
                    title=title
                )

                return add_reference_lines(fig, trend_df, y, reference_lines)

            trend_df = (
                temp_df
                .groupby(x)[y]
                .sum()
                .reset_index()
                .sort_values(by=x)
            )

            title = update_title()
            fig = px.line(trend_df, x=x, y=y, title=title)
            return add_reference_lines(fig, trend_df, y, reference_lines)

    grouped_df = apply_aggregation(df, x, y, aggregation)

    grouped_df, warning = apply_sort_and_limit(
        grouped_df,
        sort_by,
        sort_order,
        limit
    )

    title = update_title(warning)


    if chart_type == "Bar Chart":
        if group_by and group_by in df.columns:
            grouped_df = (
                df.groupby([x, group_by])[y]
                .sum()
                .reset_index()
            )
            grouped_df, warning = apply_sort_and_limit(
                grouped_df,
                y,
                sort_order,
                limit
            )
            title = update_title(warning)
            fig = px.bar(
                grouped_df,
                x=x,
                y=y,
                color=group_by,
                title=title
            )
        else:
            fig = px.bar(grouped_df, x=x, y=y, title=title)

        return add_reference_lines(fig, grouped_df, y, reference_lines)

    if chart_type == "Pie Chart":
        fig = px.pie(grouped_df, names=x, values=y, title=title)
        return fig

    #if chart_type == "Line Chart":
    #    fig = px.line(grouped_df, x=x, y=y, title=title)
    #    return add_reference_lines(fig, grouped_df, y, reference_lines)

    if chart_type == "Scatter Plot":
        scatter_df, warning = apply_sort_and_limit(
            df,
            sort_by,
            sort_order,
            limit
        )

        title = update_title(warning)

        fig = px.scatter(scatter_df, x=x, y=y, title=title)
        return add_reference_lines(fig, scatter_df, y, reference_lines)

    fig = px.bar(grouped_df, x=x, y=y, title=title)
    return add_reference_lines(fig, grouped_df, y, reference_lines)
