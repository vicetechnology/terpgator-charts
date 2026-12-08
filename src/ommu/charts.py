"""Charts for the Milestone 2 browser page.

These helpers read the committed weekly tables and the saved figures.
They do not fit a model and they do not call the network.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib

if "matplotlib.pyplot" not in sys.modules:
    matplotlib.use("Agg")
import pandas as pd
import seaborn as sns
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

sns.set_theme(style="whitegrid", context="notebook")

from .config import ProjectPaths

MEASURES = {
    "THC share": "thc_share",
    "Flower share": "flower_share",
}

MODEL_ORDER = (
    "baseline_last_week",
    "baseline_same_week_last_year",
    "ridge_calendar",
    "ridge_external",
    "forest_external",
)

MODEL_LABELS = {
    "baseline_last_week": "Last week",
    "baseline_same_week_last_year": "Same week last year",
    "ridge_calendar": "Calendar ridge",
    "ridge_external": "External ridge",
    "forest_external": "Forest",
}

SERIES_LABELS = {
    "dlog_smoking": "Flower log change",
    "dlog_thc": "THC log change",
    "d_thc_share": "THC share change",
}


@dataclass(frozen=True)
class SavedFigure:
    """One PNG written by ``python -m ommu.cli model``."""

    filename: str
    title: str
    caption: str
    note: str = ""


SAVED_FIGURES: tuple[SavedFigure, ...] = (
    SavedFigure(
        "m2_01_volume_and_storms.png",
        "Statewide volume and storm weeks",
        "Statewide flower and other THC. Each vertical line is a week whose dispensing window contained a tropical cyclone within 100 miles of a dispensary city.",
    ),
    SavedFigure(
        "m2_02_validation_rmse.png",
        "Validation RMSE",
        "Validation RMSE for 2024–2025. Lower is closer. The last-week baseline predicts that the change is zero.",
    ),
    SavedFigure(
        "m2_03_flower_change_fit.png",
        "Flower log change",
        "Log change in smokable ounces. The dashed line is January 1, 2026, the first holdout week.",
    ),
    SavedFigure(
        "m2_04_importance.png",
        "Permutation importance",
        "Permutation importance on the validation weeks for the selected flower model and the selected share model.",
        "The share panel has its own axis. Its largest bar is about 4e-7. Next to a share RMSE near 0.009, a bar you can see is still nothing.",
    ),
    SavedFigure(
        "m2_05_share_vs_stores.png",
        "Share change and store change",
        "Each point is one company in one 2024 or 2025 week. Share is in percentage points.",
    ),
    SavedFigure(
        "m2_06_residual_vs_temp.png",
        "Flower residual and temperature",
        "Flower-model residuals in the validation years against that week's store-weighted temperature.",
    ),
    SavedFigure(
        "m2_07_addition_path.png",
        "Volume per location after a new store",
        "Median change in volume per location after a company adds one store, against weeks with no store change.",
    ),
    SavedFigure(
        "m2_08_trulieve_premium.png",
        "Trulieve premium",
        "Trulieve's share of stores, other THC, and flower. The dashed line is the October 8, 2021 Harvest transfer.",
    ),
    SavedFigure(
        "m2_09_per_patient.png",
        "THC and flower per patient",
        "Milligrams and ounces per active patient. The rust line removes April 20, Thanksgiving, and the year-end window.",
    ),
)


def load_weekly(paths: ProjectPaths) -> tuple[pd.DataFrame, pd.DataFrame]:
    statewide = pd.read_csv(paths.processed / "statewide_week.csv", parse_dates=["report_date"])
    company = pd.read_csv(paths.processed / "company_week.csv", parse_dates=["report_date"])
    return statewide, company


def load_metrics(paths: ProjectPaths) -> pd.DataFrame:
    return pd.read_csv(paths.processed / "model_metrics.csv")


def figure_path(paths: ProjectPaths, filename: str) -> Path:
    return paths.root / "docs" / "figures" / filename


def company_menu(company: pd.DataFrame) -> pd.DataFrame:
    """One row per company, using the name on its latest week."""

    latest = company.sort_values("report_date").groupby("operator_id", as_index=False).tail(1)
    menu = latest[["operator_id", "operator_canonical"]].sort_values(
        "operator_canonical",
        kind="mergesort",
    )
    return menu.reset_index(drop=True)


def _company_rows(company: pd.DataFrame, operator_id: str) -> pd.DataFrame:
    part = company.loc[company["operator_id"] == operator_id].sort_values("report_date")
    if part.empty:
        raise KeyError(operator_id)
    return part


def _optional_float(value: object) -> float | None:
    if value is None or pd.isna(value):
        return None
    return float(value)


def company_snapshot(company: pd.DataFrame, operator_id: str) -> dict[str, object]:
    """Latest printed week for one company. A blank stays blank."""

    part = _company_rows(company, operator_id)
    last = part.iloc[-1]
    stores = _optional_float(last["stores"])
    return {
        "operator_id": operator_id,
        "name": str(last["operator_canonical"]),
        "report_date": last["report_date"],
        "weeks": int(part["report_date"].nunique()),
        "stores": None if stores is None else int(stores),
        "thc_share": _optional_float(last["thc_share"]),
        "flower_share": _optional_float(last["flower_share"]),
    }


def company_share_figure(
    company: pd.DataFrame,
    statewide: pd.DataFrame,
    operator_id: str,
    measure: str,
) -> Figure:
    """One company's share, with storm weeks marked.

    A missing share is left missing. The line is not interpolated.
    The canvas is Agg so the figure can be drawn off the main thread.
    """

    if measure not in MEASURES:
        raise ValueError(measure)
    part = _company_rows(company, operator_id)
    column = MEASURES[measure]
    storms = statewide.loc[statewide["storm_flag"] == 1, "report_date"]
    figure = Figure(figsize=(11, 4.2))
    FigureCanvasAgg(figure)
    axis = figure.add_subplot(1, 1, 1)
    axis.plot(part["report_date"], part[column] * 100, color="#1f4e79", label=measure)
    for storm_date in storms:
        axis.axvline(storm_date, color="#b85c38", alpha=0.25, linewidth=1)
    axis.set_ylabel(f"{measure} (percent)")
    axis.set_xlabel("Report date")
    axis.set_title(f"{part.iloc[-1]['operator_canonical']}: {measure}")
    figure.tight_layout()
    return figure


def validation_scores(metrics: pd.DataFrame) -> pd.DataFrame:
    """2024-2025 RMSE in the same model order as the validation chart.

    A model the table does not score, including same-week-last-year for share,
    is left blank.
    """

    validation = metrics.loc[metrics["split"] == "validation"]
    rows: list[dict[str, object]] = []
    for series, target in SERIES_LABELS.items():
        for model in MODEL_ORDER:
            hit = validation.loc[(validation["series"] == series) & (validation["model"] == model)]
            row: dict[str, object] = {
                "Target": target,
                "Model": MODEL_LABELS[model],
                "Weeks": pd.NA,
                "RMSE": pd.NA,
                "MAE": pd.NA,
            }
            if not hit.empty:
                row["Weeks"] = int(hit["n"].iloc[0])
                row["RMSE"] = float(hit["rmse"].iloc[0])
                row["MAE"] = float(hit["mae"].iloc[0])
            rows.append(row)
    return pd.DataFrame(rows)
