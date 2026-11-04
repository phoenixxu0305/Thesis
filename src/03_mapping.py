"""
03_mapping.py  (Phase 3)

Writes output/tables/code_mapping.csv (and a readable .md), the authoritative
map from each China HS8 code to a metal and a treated / comparison / exclude
group, with a reason and source per row. The assignments come from the thesis
proposal (section 4.1), which transcribes MOFCOM & GACC Announcement No. 23 of
2023 via Deloitte China (2023); the proposal is authoritative per the PRD.

As an independent cross-check, each row also carries the in-window median
implied unit value (USD/kg) computed from the export panel. These line up with
known price levels for each metal and so corroborate the labels (for example
the two germanium codes price near $1,300-1,700/kg and the two gallium codes
near $350-400/kg).

No row is guessed. Nothing here is marked NEEDS_REVIEW because every assignment
is confirmed by the proposal and corroborated by the unit values. The genuinely
open item is whether to *add* more comparison metals; that is a question for
Prof. Ma, written to docs/questions_for_professor.md (not generated here).

Run:  python src/03_mapping.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import io_utils as io  # noqa: E402

SRC = ("MOFCOM & GACC Announcement No. 23 of 2023; Deloitte China (2023); "
       "transcribed in thesis proposal (FINAL) s.4.1")

# hs8: (description, reason, needs_review, notes)
ROWS = {
    "81129210": (
        "Germanium, unwrought; waste and scrap; powders",
        "Named gallium/germanium item under the 2023 controls (germanium).",
        "no", ""),
    "81129290": (
        "Gallium, unwrought; waste and scrap; powders",
        "Named gallium/germanium item under the 2023 controls (gallium).",
        "no", ""),
    "81129910": (
        "Germanium, wrought (articles other than unwrought)",
        "Named gallium/germanium item under the 2023 controls (germanium).",
        "no", ""),
    "81129990": (
        "Gallium, wrought (articles other than unwrought)",
        "Named gallium/germanium item under the 2023 controls (gallium).",
        "no", ""),
    "81041100": (
        "Magnesium, unwrought, at least 99.8% by weight",
        "Main comparison. Not controlled in 2023; China is a dominant exporter, "
        "so it tracks common demand and exchange-rate shifts without the "
        "treatment. Proposal designates it the main comparison.",
        "no",
        "Proposal note: Japan and South Korea buy almost all magnesium from "
        "China, so magnesium works as a comparison for exports."),
    "81129230": (
        "Indium, unwrought",
        "Secondary comparison. Not controlled during the window (indium was "
        "controlled only from February 2025, after the sample ends).",
        "no",
        "CAVEAT (proposal s.5.2): indium was itself rising before the 2023 "
        "controls, so Analysis A reports results with and without indium."),
    "81129930": (
        "Indium, wrought (articles other than unwrought)",
        "Secondary comparison. Not controlled during the window (indium "
        "controlled only from February 2025).",
        "no",
        "CAVEAT: same indium pre-trend caveat as 81129230."),
    "28256000": (
        "Germanium oxides and zirconium dioxide",
        "Excluded. The heading combines germanium oxides with zirconium "
        "dioxide and is mostly zirconium dioxide, with a very low unit value, "
        "so it does not cleanly measure controlled germanium.",
        "no",
        "Proposal s.4.1 excludes this line. Median unit value here is ~$8/kg, "
        "consistent with mostly zirconium dioxide rather than germanium."),
}


def metal_characteristics() -> pd.DataFrame:
    """China's share of world production in 2022, one row per analysis metal,
    from the USGS values transcribed in ``config.METAL_CHARACTERISTICS``. A row
    with any missing number is marked TODO and its share left blank."""
    records = []
    for metal, m in C.METAL_CHARACTERISTICS.items():
        codes = [h for h, v in C.HS8_MAPPING.items() if v[0] == metal]
        ok = (m["china_production"] is not None
              and m["world_production"] is not None and m["page"] is not None)
        records.append({
            "metal": metal,
            "hs8_codes": " ".join(codes),
            "group": C.HS8_MAPPING[codes[0]][1],
            "year": m["year"],
            "usgs_table": m["table"],
            "unit": m["unit"],
            "china_production": m["china_production"],
            "world_production": m["world_production"],
            "china_share_world_production":
                round(m["china_production"] / m["world_production"], 4) if ok else None,
            "reserves_note": m["reserves_note"],
            "source": m["source"],
            "page": m["page"],
            "status": "ok" if ok else "TODO",
            "note": m["note"],
        })
    return pd.DataFrame(records)


def main() -> None:
    C.OUT_TABLES.mkdir(parents=True, exist_ok=True)

    mc = metal_characteristics()
    mc.to_csv(C.OUT_TABLES / "metal_characteristics.csv", index=False)
    print(f"Wrote metal_characteristics.csv ({(mc['status'] == 'TODO').sum()} "
          "rows still TODO)")

    # independent corroboration: in-window median implied unit value per code
    ce = io.load_china_exports(window_only=True)
    uv = (ce[ce["quantity"] > 0].groupby("hs8")["unit_value"].median())

    records = []
    for hs8, (desc, reason, review, notes) in ROWS.items():
        metal, group, _ = C.HS8_MAPPING[hs8]
        records.append({
            "hs8": hs8,
            "description": desc,
            "metal": metal,
            "group": group,
            "reason": reason,
            "source": SRC,
            "needs_review": review,
            "median_unit_value_usd_per_kg": round(float(uv.get(hs8)), 0)
            if hs8 in uv.index else None,
            "notes": notes,
        })
    df = pd.DataFrame(records)
    # order: treated, comparison_main, comparison_secondary, exclude
    order = {"treated": 0, "comparison_main": 1,
             "comparison_secondary": 2, "exclude": 3}
    df = df.sort_values(by="group", key=lambda s: s.map(order)).reset_index(drop=True)

    csv_path = C.OUT_TABLES / "code_mapping.csv"
    md_path = C.OUT_TABLES / "code_mapping.md"
    df.to_csv(csv_path, index=False)

    show = df[["hs8", "description", "metal", "group",
               "median_unit_value_usd_per_kg", "needs_review"]]
    md = ["# China HS8 code mapping",
          "",
          "Generated by `src/03_mapping.py`. Full reasons, sources and notes are "
          "in `code_mapping.csv`. Unit values are the in-window median implied "
          "unit value (USD/kg) from the export panel, shown as an independent "
          "corroboration of each metal label.",
          "",
          show.to_markdown(index=False),
          "",
          f"Rows marked NEEDS_REVIEW: **{int((df['needs_review'] == 'yes').sum())}**.",
          "",
          "Summary: 4 treated (gallium and germanium), 1 main comparison "
          "(magnesium), 2 secondary comparison (indium, with a pre-trend "
          "caveat), 1 excluded (germanium oxide line, mostly zirconium "
          "dioxide). See `docs/questions_for_professor.md` for the request to "
          "expand the comparison group.",
          ""]
    md_path.write_text("\n".join(md))

    print(f"Wrote {csv_path.relative_to(C.ROOT)} ({len(df)} rows)")
    print(f"Wrote {md_path.relative_to(C.ROOT)}")
    print(df[["hs8", "metal", "group", "median_unit_value_usd_per_kg"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
