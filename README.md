# 🤖 AI Dashboard Generator
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![Gemini](https://img.shields.io/badge/Google-Gemini-blue)
![RAG](https://img.shields.io/badge/RAG-ChromaDB-green)

AI-powered dashboard generator with automatic schema detection, natural language dashboard editing, and RAG-enhanced analytics.

---

## 🚀 Overview

AI Dashboard Generator analyzes uploaded datasets, detects the schema automatically, generates meaningful KPIs and charts, and allows users to customize the dashboard using natural language commands powered by Google Gemini and Retrieval-Augmented Generation (RAG).

The application automates dashboard generation by combining schema detection, AI-powered dashboard editing, and retrieval-augmented prompting into a single interactive workflow.

---

## 🎯 Demo

Upload a CSV or Excel dataset and let AI automatically generate an interactive dashboard.

You can then modify the dashboard using plain English commands such as:

- Show Top 5 Electronics in West
- Add average reference line to Sales by Region
- Change Sales by Category to Pie Chart
- Filter dashboard for Office Supplies

The application updates the dashboard instantly without requiring any manual coding.

---

## 📸 Screenshots

### Dashboard Overview

The generated dashboard includes automatic KPIs, interactive charts, and an AI activity panel.

![Dashboard Overview](assets/dashboard_overview.png)

---

### Natural Language Dashboard Editing

Modify dashboards using plain English commands without writing code.

![AI Editing](assets/ai_editing.png)

---

### Advanced Dashboard Features

Chart-level filters, sorting, Top-N operations, and reference lines are automatically applied by AI.

![Advanced Features](assets/advanced_features.png)

---

### Developer Mode

Inspect the detected schema and generated dashboard JSON for debugging and development.

![Developer Mode](assets/developer_mode.png)

---

### Import & Export

Import saved dashboard configurations or export dashboards and filtered datasets.

![Import Export](assets/import_export.png)

---

## ✨ Features

- 📂 Upload CSV or Excel datasets
- 🧠 Automatic schema detection
- 📊 Automatic KPI generation
- 📈 Automatic chart recommendations
- 🎨 Interactive Plotly visualizations
- 💬 Modify dashboards using natural language
- 🤖 Google Gemini powered dashboard editing
- 📚 Retrieval-Augmented Generation (RAG) for dashboard rules
- 🔄 Undo and Reset dashboard changes
- 📥 Import dashboard layouts from JSON
- 📤 Export filtered datasets as CSV
- 💾 Export dashboard layouts as JSON
- 🛡 Dashboard validation to prevent invalid AI modifications
- 🏷 Chart badges displaying applied filters
- 👨‍💻 Developer Mode for inspecting dashboard plans

---

## 🛠 Tech Stack

| Category | Technologies |
|----------|--------------|
| **Programming Language** | Python |
| **Web Framework** | Streamlit |
| **AI Model** | Google Gemini |
| **Retrieval-Augmented Generation (RAG)** | ChromaDB, Sentence Transformers |
| **Data Processing** | Pandas |
| **Visualization** | Plotly |
| **Data Formats** | CSV, Excel, JSON |
| **Environment Management** | Python Virtual Environment |

---

## 📂 Project Structure

```text
ai_dashboard_generator/
│
├── assets/                 # Screenshots for README
├── knowledge_base/         # RAG knowledge files
├── rag_db/                 # Chroma vector database
├── sample_data/            # Sample datasets
│
├── app.py                  # Main Streamlit application
├── ai_engine.py            # Gemini + dashboard editing
├── chart_engine.py         # Plotly chart generation
├── dashboard_engine.py     # Dashboard plan generation
├── schema_engine.py        # Automatic schema detection
├── rag_engine.py           # Retrieval-Augmented Generation
├── build_rag.py            # Build vector database
├── kpi_engine.py           # KPI generation
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ⚙️ Installation

Clone the repository

```bash
git clone https://github.com/VibhorDean/ai-dashboard-generator.git
```

Move into the project directory

```bash
cd ai-dashboard-generator
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the environment

**Windows**

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

---

## 🚀 Example AI Commands

The dashboard can be modified using natural language.

Examples:

- Show Top 5 Electronics in West
- Change Sales by Region to Pie Chart
- Add average reference line to Sales by Region
- Show Profit Trend grouped by Category
- Sort Sales by descending order
- Filter dashboard for Office Supplies
- Add Region filter
- Reset dashboard

---

## 🚀 Roadmap

- SQL database connectivity
- Conversational business intelligence assistant
- Dashboard sharing
- Dashboard templates
- PDF and PowerPoint export
- Multi-user authentication
- AI-generated business insights
- Cloud deployment