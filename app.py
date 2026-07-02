import pandas as pd
import streamlit as st
import copy
import json

from schema_engine import (
    analyze_schema,
    generate_chart_recommendations
)
from chart_engine import create_chart
from dashboard_engine import generate_dashboard_plan
from ai_engine import (
    process_dashboard_command,
    validate_dashboard_plan
)

def format_chart_filters(chart):
    filters = chart.get("filters", [])
    badges = []
    for f in filters:
        if not isinstance(f, dict):
            continue
        column = f.get("column")
        operator = f.get("operator")
        value = f.get("value")
        if isinstance(value, list):
            value = ", ".join(map(str, value))
        if column and operator and value is not None:
            badges.append(f"{column} {operator} {value}")
    if chart.get("limit"):
        badges.append(f"Top {chart.get('limit')}")
    return badges

def show_column_group(title, columns, icon):
    if not columns:
        return
    st.markdown(f"### {icon} {title}")
    for col in columns:
        st.write(f"• {col}")


def process_imported_dashboard(imported_plan, schema):
    dashboard_plan, warnings = validate_dashboard_plan(
        imported_plan,
        schema,
        return_warnings=True
    )
    return dashboard_plan, warnings

st.set_page_config(
    page_title="AI Dashboard Generator",
    layout="wide"
)

st.title("AI Dashboard Generator")
st.caption("Upload a CSV or Excel file and use AI to build and customize interactive dashboards.git --version")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel File",
    type=["csv", "xlsx"]
)
dashboard_file = st.file_uploader(
    "Import Dashboard Layout (.json)",
    type=["json"],
    help="Load a previously exported dashboard configuration."
)

if "dashboard_plan" not in st.session_state:
    st.session_state.dashboard_plan = None
if "base_dashboard_plan" not in st.session_state:
    st.session_state.base_dashboard_plan = None
if "dashboard_history" not in st.session_state:
    st.session_state.dashboard_history = []

if "developer_mode" not in st.session_state:
    st.session_state.developer_mode = False

if "ai_warnings" not in st.session_state:
    st.session_state.ai_warnings = []

if "ai_activity" not in st.session_state:
    st.session_state.ai_activity = []

if dashboard_file and not uploaded_file:
    st.info("Please upload the dataset first. Dashboard JSON needs a CSV/Excel file to render charts.")

if uploaded_file:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    schema = analyze_schema(df)

    if dashboard_file is not None:
        try:
            imported_plan = json.load(dashboard_file)
            dashboard_plan, import_warnings = process_imported_dashboard(
                imported_plan,
                schema
            )
            st.session_state.dashboard_plan = dashboard_plan
            st.session_state.base_dashboard_plan = dashboard_plan
            st.session_state.ai_warnings = import_warnings
            st.success("Dashboard imported successfully.")
            if import_warnings:
                for warning in import_warnings:
                    st.warning(warning)
        except Exception as error:
            st.error(f"Could not import dashboard JSON: {error}")

    if st.session_state.dashboard_plan is None:
        original_plan = generate_dashboard_plan(schema)

        st.session_state.base_dashboard_plan = original_plan
        st.session_state.dashboard_plan = original_plan

    dashboard_plan = st.session_state.dashboard_plan

    if st.button("Reset Dashboard"):
        st.session_state.dashboard_plan = (
            st.session_state.base_dashboard_plan
        )
        st.rerun()
    if st.button("Undo Last Change"):
        if st.session_state.dashboard_history:
            st.session_state.dashboard_plan = (
                st.session_state.dashboard_history.pop()
            )
            st.rerun()
        else:
            st.warning("No previous dashboard state to undo.")

    user_command = st.text_input(
        "Modify dashboard using English"
    )

    if user_command:
        reset_commands = [
            "reset",
            "revert",
            "revert all changes",
            "undo everything",
            "restore dashboard",
            "restore original dashboard"
        ]
        if user_command.lower().strip() in reset_commands:
            st.session_state.dashboard_history.append(
                copy.deepcopy(dashboard_plan)
            )

            st.session_state.dashboard_plan = (
                st.session_state.base_dashboard_plan
            )

            dashboard_plan = st.session_state.dashboard_plan

            st.success("Dashboard reset to original state.")

        else:
            st.session_state.dashboard_history.append(
                copy.deepcopy(dashboard_plan)
            )

            st.session_state.ai_warnings = []
            with st.spinner(" ⚡ Generating dashboard changes..."):
                dashboard_plan, ai_warnings = process_dashboard_command(
                    user_command,
                    schema,
                    dashboard_plan
                )
            st.session_state.ai_warnings = ai_warnings

            st.session_state.dashboard_plan = dashboard_plan

            if st.session_state.developer_mode:
                with st.expander("AI Updated Plan", expanded=False):
                    st.json(dashboard_plan)
            st.success(f"Applied command: {user_command}")
            st.session_state.ai_activity.insert(
                0,
                f"✔ {user_command}"
            )
            st.session_state.ai_activity = st.session_state.ai_activity[:10]
            if st.session_state.ai_warnings:
                for warning in st.session_state.ai_warnings:
                    st.warning(warning)

    filtered_df = df.copy()

    st.markdown("### Filters")

    for filter_item in dashboard_plan.get("filters", []):
        if isinstance(filter_item, dict):
            filter_col = filter_item.get("column")
            filter_type = filter_item.get("type", "categorical")
        else:
            filter_col = filter_item
            filter_type = "categorical"

        if filter_col not in filtered_df.columns:
            continue

        if filter_type == "categorical":
            selected_values = st.multiselect(
                filter_col,
                sorted(
                    filtered_df[filter_col]
                    .dropna()
                    .astype(str)
                    .unique()
                )
            )

            if selected_values:
                filtered_df = filtered_df[
                    filtered_df[filter_col]
                    .astype(str)
                    .isin(selected_values)
                ]


        elif filter_type in ["date_range", "date"]:
            temp_dates = pd.to_datetime(
                filtered_df[filter_col],
                errors="coerce"
            )

            min_date = temp_dates.min()
            max_date = temp_dates.max()

            if pd.notna(min_date) and pd.notna(max_date):
                selected_range = st.date_input(
                    filter_col,
                    value=(min_date.date(), max_date.date())
                )

                if len(selected_range) == 2:
                    start_date, end_date = selected_range

                    filtered_df = filtered_df[
                        (temp_dates.dt.date >= start_date) &
                        (temp_dates.dt.date <= end_date)
                        ]

    chart_recommendations = generate_chart_recommendations(schema)

    numeric_cols = schema["measures"]
    categorical_cols = schema["categories"]
    date_cols = schema["dates"]
    id_cols = schema["identifiers"]
    flag_cols = schema["flags"]
    label_cols = schema["labels"]

    left_panel, main_panel = st.columns([1, 3])

    with left_panel:
        st.subheader("🧠 Dashboard Assistant")
        st.markdown("### Recent AI Activity")
        if st.session_state.ai_activity:
            for activity in st.session_state.ai_activity:
                st.write(activity)
        else:
            st.caption("No AI actions yet.")

        st.session_state.developer_mode = st.toggle(
            "🛠 Developer Mode",
            value=st.session_state.developer_mode
        )
        st.markdown("### Dashboard Suggestions")

        st.markdown("### Recommended Charts")
        for rec in chart_recommendations[:5]:
            st.write(f"📊 {rec['title']}")

        st.markdown("### Detected Columns")

        show_column_group("Measures", numeric_cols, "📊")
        show_column_group("Categories", categorical_cols, "🏷")
        show_column_group("Dates", date_cols, "📅")
        show_column_group("Flags", flag_cols, "🚩")
        show_column_group("Labels", label_cols, "📝")
        show_column_group("Identifiers", id_cols, "🆔")

        if st.session_state.developer_mode:
            with st.expander("Dashboard Plan"):
                st.json(dashboard_plan)

    with main_panel:
        st.subheader("Generated Dashboard")

        if filtered_df.empty:
            st.warning(
                "No data matches your current filters. Try removing one or more filters."
            )
        else:
            if dashboard_plan.get("kpis"):

                kpi_cols = st.columns(
                    min(len(dashboard_plan.get("kpis", [])), 6)
                )

                for i, kpi in enumerate(
                        dashboard_plan.get("kpis", [])[:6]
                ):
                    aggregation = kpi.get("aggregation", "avg")
                    column = kpi.get("column")
                    title = kpi.get("title", "KPI")

                    if aggregation == "row_count":
                        value = len(filtered_df)

                    elif (
                            aggregation == "count_distinct"
                            and column in filtered_df.columns
                    ):
                        value = filtered_df[column].nunique()

                    elif column in filtered_df.columns:

                        if aggregation == "sum":
                            value = filtered_df[column].sum()
                        elif aggregation == "count":
                            value = filtered_df[column].count()
                        elif aggregation == "min":
                            value = filtered_df[column].min()
                        elif aggregation == "max":
                            value = filtered_df[column].max()
                        elif aggregation == "median":
                            value = filtered_df[column].median()
                        else:
                            value = filtered_df[column].mean()

                    else:
                        value = None

                    if value is not None:
                        kpi_cols[i].metric(
                            title,
                            round(value, 2) if isinstance(value, float) else value
                        )

            st.divider()

            charts = dashboard_plan.get("charts", [])

            for i in range(0, len(charts), 2):
                cols = st.columns(2)

                for j in range(2):
                    if i + j >= len(charts):
                        continue

                    chart = charts[i + j]

                    with cols[j]:
                        st.markdown(f"#### {chart.get('title', 'Chart')}")
                        badges = format_chart_filters(chart)
                        if badges:
                            badge_text = " &nbsp; ".join(
                                [
                                    f"<span style='background-color:#eef2ff; color:#1e3a8a; "
                                    f"padding:4px 8px; border-radius:999px; font-size:12px;'>"
                                    f"{badge}</span>"
                                    for badge in badges
                                ]
                            )
                            st.markdown(
                                badge_text,
                                unsafe_allow_html=True
                            )
                        try:
                            fig = create_chart(
                                filtered_df,
                                chart
                            )
                            if fig is None:
                                st.info("No data available after applying filters.")
                            else:
                                st.plotly_chart(
                                    fig,
                                    width="stretch"
                                )
                        except ValueError:
                            st.info("No data available after applying filters.")
            st.divider()

            st.markdown("### Export Options")
            default_name = uploaded_file.name.rsplit(".", 1)[0] + "_dashboard"
            export_name = st.text_input(
                "Export filename",
                value=default_name
            )
            export_col1, export_col2 = st.columns(2)
            with export_col1:
                csv_data = filtered_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇ Download Filtered CSV",
                    data=csv_data,
                    file_name=f"{export_name}.csv",
                    mime="text/csv"
                )
            with export_col2:
                dashboard_json = json.dumps(
                    dashboard_plan,
                    indent=2
                )
                st.download_button(
                    label="⬇ Download Dashboard JSON",
                    data=dashboard_json,
                    file_name=f"{export_name}.json",
                    mime="application/json"
                )
            st.divider()


        with st.expander("Dataset Preview"):
            st.dataframe(
                filtered_df.head(20).astype(str)
            )

        with st.expander("Dataset Summary"):
            st.write(
                filtered_df.describe(include="all")
            )
