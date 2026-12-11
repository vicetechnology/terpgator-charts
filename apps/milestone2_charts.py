"""Local browser view of the Milestone 2 charts.

Run from the repository root:

    streamlit run apps/milestone2_charts.py

The page reads docs/figures and the committed weekly tables. It does not fit
a model and it does not use the network.
"""

from __future__ import annotations

from ommu.charts import (
    MEASURES,
    SAVED_FIGURES,
    company_menu,
    company_share_figure,
    company_snapshot,
    figure_path,
    load_metrics,
    load_weekly,
    validation_scores,
)
from ommu.config import ProjectPaths

import pandas as pd
import streamlit as st


st.set_page_config(page_title="TerpGator Milestone 2", layout="wide")


@st.cache_data
def _tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    paths = ProjectPaths.from_root()
    statewide, company = load_weekly(paths)
    return statewide, company, load_metrics(paths)


def _percent(value: float | None) -> str:
    if value is None:
        return "blank"
    return f"{value * 100:.1f}%"


def _date_label(value: pd.Timestamp) -> str:
    return f"{value.strftime('%B')} {value.day}, {value.year}"


statewide, company, metrics = _tables()
paths = ProjectPaths.from_root()
menu = company_menu(company)
names = dict(zip(menu["operator_id"], menu["operator_canonical"]))
operator_ids = menu["operator_id"].tolist()
default_company = operator_ids.index("trulieve") if "trulieve" in operator_ids else 0

st.title("Milestone 2 charts")
first_report = pd.to_datetime(statewide["report_date"]).min()
last_report = pd.to_datetime(statewide["report_date"]).max()
st.caption(
    f"{_date_label(first_report)} through {_date_label(last_report)}. "
    "This page reads the saved figures and the committed weekly tables. "
    "It does not fit a model and it does not download anything."
)

st.header("One company")
st.caption(
    "THC share is that company's mg THC divided by mapped-company mg THC that week. "
    "Flower share uses ounces. A blank share stays blank."
)
company_col, measure_col = st.columns([2, 1], vertical_alignment="bottom")
with company_col:
    operator_id = st.selectbox(
        "Company",
        operator_ids,
        index=default_company,
        format_func=lambda item: names[item],
        key="company",
    )
with measure_col:
    measure = st.segmented_control(
        "Measure",
        list(MEASURES),
        default="THC share",
        required=True,
        key="measure",
    )

chart = company_share_figure(company, statewide, operator_id, measure)
st.pyplot(chart, width="stretch", alt=f"{names[operator_id]} {measure}")

snapshot = company_snapshot(company, operator_id)
storm_weeks = int((statewide["storm_flag"] == 1).sum())
st.caption(
    f"{snapshot['weeks']} weeks. {storm_weeks} storm weeks are marked, "
    "one line for each dispensing window with a tropical cyclone within 100 miles of a dispensary city."
)
stats = st.columns(4)
stats[0].metric("Latest report", _date_label(snapshot["report_date"]))
stats[1].metric("THC share", _percent(snapshot["thc_share"]))
stats[2].metric("Flower share", _percent(snapshot["flower_share"]))
stats[3].metric("Stores", "blank" if snapshot["stores"] is None else f"{snapshot['stores']}")

st.header("Validation scores, 2024-2025")
st.caption(
    "Lower RMSE is closer. The last-week row predicts that the change is zero. "
    "Same week last year is not defined for share, so that cell stays blank. "
    "2026 was scored once after the penalty was chosen and is not in this table."
)
st.dataframe(
    validation_scores(metrics),
    hide_index=True,
    width="stretch",
    alt="Validation RMSE for 2024 and 2025",
    column_config={
        "Weeks": st.column_config.NumberColumn(format="%d"),
        "RMSE": st.column_config.NumberColumn(format="%.5f"),
        "MAE": st.column_config.NumberColumn(format="%.5f"),
    },
)

st.header("Saved figures")
for item in SAVED_FIGURES:
    st.markdown(f"**{item.caption}**")
    path = figure_path(paths, item.filename)
    if path.is_file():
        st.image(str(path), width="stretch", alt=item.title)
    else:
        st.error(f"Missing {item.filename}. The saved figures live in docs/figures.")
    if item.note:
        st.caption(item.note)
