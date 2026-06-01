# AI for Games QA — MVP

Minimal viable product demonstrating an AI testing agent, a live monitoring dashboard, and a reporting dashboard using Streamlit.

Quick start

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the Streamlit app:

```powershell
streamlit run app.py
```

The app provides a sidebar to start/stop a simulated AI agent that generates test events and bug reports. Use the "Live Monitor" and "Reports" tabs to inspect activity and found issues.
