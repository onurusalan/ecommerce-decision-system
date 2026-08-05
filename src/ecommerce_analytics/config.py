from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    raw: Path
    processed: Path
    reports: Path
    outputs: Path
    docs: Path
    sql: Path
    assets: Path

    @classmethod
    def from_root(cls, root: Path) -> "ProjectPaths":
        root = root.resolve()
        return cls(
            root=root,
            raw=root / "data" / "raw" / "source",
            processed=root / "data" / "processed",
            reports=root / "reports",
            outputs=root / "outputs",
            docs=root / "docs",
            sql=root / "sql",
            assets=root / "assets",
        )

    def ensure_directories(self) -> None:
        for directory in (
            self.raw,
            self.processed,
            self.reports,
            self.outputs,
            self.docs,
            self.sql,
            self.assets,
        ):
            directory.mkdir(parents=True, exist_ok=True)


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


SOURCE_FILENAME = "online_retail_II.xlsx"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/502/online%2Bretail%2Bii.zip"
SOURCE_PAGE = "https://archive.ics.uci.edu/dataset/502/online+retail+ii"
SOURCE_DOI = "https://doi.org/10.24432/C5CG6D"
