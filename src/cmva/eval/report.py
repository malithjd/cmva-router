"""Write evaluation reports as markdown (for humans / DECISIONS.md evidence) and JSON (for code)."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

from cmva.utils import save_json


def _cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def df_to_md(df: pd.DataFrame, digits: int = 3) -> str:
    if df is None or df.empty:
        return "_(empty)_"

    def fmt(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}f}"
        return _cell(x)

    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def write_report(name: str, sections: list[tuple[str, object]], out_dir: str | Path, meta: dict | None = None) -> Path:
    """sections: [(title, DataFrame | str | dict)]. Writes <out_dir>/<name>.md and <name>.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [f"# {name}", "", f"_generated {stamp}_", ""]
    js: dict = {"name": name, "generated": stamp, "meta": meta or {}, "sections": {}}
    if meta:
        md += ["| key | value |", "|---|---|", *[f"| {_cell(k)} | {_cell(v)} |" for k, v in meta.items()], ""]
    for title, body in sections:
        md += [f"## {title}", ""]
        if isinstance(body, pd.DataFrame):
            md.append(df_to_md(body))
            js["sections"][title] = body.replace({np.nan: None}).to_dict(orient="records")
        elif isinstance(body, dict):
            md += [f"- **{k}**: {v}" for k, v in body.items()]
            js["sections"][title] = body
        else:
            md.append(str(body))
            js["sections"][title] = str(body)
        md.append("")
    path = out_dir / f"{name}.md"
    path.write_text("\n".join(md))
    save_json(js, out_dir / f"{name}.json")
    return path
