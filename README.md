# TerpGator Milestone 2 charts

Public browser page for the CAP 5771 Milestone 2 charts. It reads the saved figures and the weekly tables committed in this repository. It does not fit a model, and it does not download anything.

The pipeline, the raw PDFs, and the SQLite database stay in the private course repository: [CAP5771-Fall2026/course-project-samuel](https://github.com/CAP5771-Fall2026/course-project-samuel).

Coverage is July 19, 2019 through November 27, 2026. The page caption reads those dates from the weekly table.

The page is live at <https://terpgator-milestone2.streamlit.app/>.

## Run locally

Python 3.11, 3.12, or 3.13.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run apps/milestone2_charts.py
```

## Streamlit Community Cloud

Deployed from this repository, branch `main`, main file `apps/milestone2_charts.py`, Python 3.12.

<https://terpgator-milestone2.streamlit.app/>
