"""Project paths, source URLs, and request settings."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


WEEKLY_UPDATES_URL = os.getenv(
    "OMMU_WEEKLY_UPDATES_URL",
    "https://knowthefactsmmj.com/about/weekly-updates/",
)
USER_AGENT = (
    "TerpGator/0.1 (+academic research; CAP 5771; "
    "contact: repository maintainer)"
)


@dataclass(frozen=True)
class ProjectPaths:
    """Resolved paths used by every pipeline stage."""

    root: Path

    @classmethod
    def from_root(cls, root: str | Path | None = None) -> "ProjectPaths":
        if root is None:
            root = Path(__file__).resolve().parents[2]
        return cls(Path(root).expanduser().resolve())

    @property
    def config(self) -> Path:
        return self.root / "config"

    @property
    def raw_pdfs(self) -> Path:
        return self.root / "data" / "raw" / "pdfs"

    @property
    def interim_text(self) -> Path:
        return self.root / "data" / "interim" / "text"

    @property
    def interim_parsed(self) -> Path:
        return self.root / "data" / "interim" / "parsed"

    @property
    def processed(self) -> Path:
        return self.root / "data" / "processed"

    @property
    def metadata(self) -> Path:
        return self.root / "data" / "metadata"

    @property
    def manifest(self) -> Path:
        return self.metadata / "report_manifest.csv"

    @property
    def database_schema(self) -> Path:
        return self.root / "database" / "schema.sql"

    @property
    def database_file(self) -> Path:
        return self.root / "database" / "terpgator.db"

    def ensure_directories(self) -> None:
        for path in (
            self.raw_pdfs,
            self.interim_text,
            self.interim_parsed,
            self.processed,
            self.metadata,
        ):
            path.mkdir(parents=True, exist_ok=True)


def request_delay() -> float:
    return float(os.getenv("OMMU_REQUEST_DELAY_SECONDS", "0.75"))


def request_timeout() -> float:
    return float(os.getenv("OMMU_REQUEST_TIMEOUT_SECONDS", "45"))

