from __future__ import annotations

from io import BytesIO
from typing import Any, Dict, List, Tuple

import pandas as pd


DISPLAY_COLS = {
    "id": "ID",
    "minute": "Min",
    "half": "Tiempo",
    "block_name": "Bloque",
    "category": "Categoría",
    "subcategory": "Subcategoría",
    "label": "Evento",
    "zone": "Zona",
    "observation": "Observación",
    "points_for": "Pts a favor",
    "points_against": "Pts en contra",
    "created_at": "Creado",
}



def events_to_df(events: List[Dict[str, Any]]) -> pd.DataFrame:
    if not events:
        return pd.DataFrame(columns=list(DISPLAY_COLS.keys()))
    df = pd.DataFrame(events).copy()
    if "minute" in df.columns:
        df["minute"] = pd.to_numeric(df["minute"], errors="coerce").fillna(0).astype(int)
    for col in ["points_for", "points_against"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    return df



def _count(df: pd.DataFrame, code: str) -> int:
    if df.empty:
        return 0
    return int((df["code"] == code).sum())



def _prefix_count(df: pd.DataFrame, prefix: str) -> int:
    if df.empty:
        return 0
    return int(df["code"].astype(str).str.startswith(prefix).sum())



def _safe_pct(num: int, den: int) -> float:
    return round((num / den) * 100, 1) if den else 0.0



def build_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    scrum_won = _count(df, "scrum_propio_ganado")
    scrum_lost = _count(df, "scrum_propio_perdido")

    line_won = _count(df, "line_propio_ganado")
    line_lost = _count(df, "line_propio_perdido")
    line_crooked = _count(df, "line_propio_torcido")

    kickoff_recovered = _count(df, "salida_propia_recuperada")
    kickoff_lost = _count(df, "salida_propia_perdida")

    recv_good = _count(df, "recepcion_salida_bien")
    recv_bad = _count(df, "recepcion_salida_mal")

    penalties_committed = _prefix_count(df, "penal_cometido_")
    penalties_for = _prefix_count(df, "penal_favor_")

    turnovers_won = _prefix_count(df, "turnover_ganado_") + _count(df, "line_rival_robado")
    turnovers_lost = _prefix_count(df, "turnover_perdido_")

    points_for = int(df.get("points_for", pd.Series(dtype=int)).sum()) if not df.empty else 0
    points_against = int(df.get("points_against", pd.Series(dtype=int)).sum()) if not df.empty else 0

    entries_22 = _count(df, "ingreso_22_rival")
    visits_22_scoring = _count(df, "visita_22_con_puntos")
    visits_22_empty = _count(df, "visita_22_sin_puntos")

    return {
        "scrum_pct": _safe_pct(scrum_won, scrum_won + scrum_lost),
        "line_pct": _safe_pct(line_won, line_won + line_lost + line_crooked),
        "kickoff_recovery_pct": _safe_pct(kickoff_recovered, kickoff_recovered + kickoff_lost),
        "reception_pct": _safe_pct(recv_good, recv_good + recv_bad),
        "scrum_won": scrum_won,
        "scrum_lost": scrum_lost,
        "line_won": line_won,
        "line_lost": line_lost,
        "line_crooked": line_crooked,
        "line_steals": _count(df, "line_rival_robado"),
        "penalties_committed": penalties_committed,
        "penalties_for": penalties_for,
        "penalty_diff": penalties_for - penalties_committed,
        "turnovers_won": turnovers_won,
        "turnovers_lost": turnovers_lost,
        "points_for": points_for,
        "points_against": points_against,
        "points_diff": points_for - points_against,
        "entries_22": entries_22,
        "visits_22_scoring": visits_22_scoring,
        "visits_22_empty": visits_22_empty,
    }



def build_half_table(df: pd.DataFrame, metric_map: Dict[str, List[str]], title: str) -> pd.DataFrame:
    halves = ["1T", "2T", "ET", "Post"]
    rows = []
    for metric_name, codes in metric_map.items():
        row = {"Métrica": metric_name}
        total = 0
        for half in halves:
            if df.empty:
                value = 0
            else:
                value = int(df[(df["half"] == half) & (df["code"].isin(codes))].shape[0])
            row[half] = value
            total += value
        row["Total"] = total
        rows.append(row)
    table = pd.DataFrame(rows)
    table.attrs["title"] = title
    return table



def build_summary_tables(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    tables = {
        "obtencion": build_half_table(
            df,
            {
                "Scrum propio ganado": ["scrum_propio_ganado"],
                "Scrum propio perdido": ["scrum_propio_perdido"],
                "Line propio ganado": ["line_propio_ganado"],
                "Line propio perdido": ["line_propio_perdido", "line_propio_torcido"],
                "Line rival robado": ["line_rival_robado"],
                "Salida propia recuperada": ["salida_propia_recuperada"],
                "Salida propia perdida": ["salida_propia_perdida"],
                "Recepción de salida bien": ["recepcion_salida_bien"],
                "Recepción de salida mal": ["recepcion_salida_mal"],
            },
            "Obtención",
        ),
        "disciplina": build_half_table(
            df,
            {
                "Penales cometidos": [code for code in df["code"].unique() if str(code).startswith("penal_cometido_")] if not df.empty else [],
                "Penales a favor": [code for code in df["code"].unique() if str(code).startswith("penal_favor_")] if not df.empty else [],
            },
            "Disciplina",
        ),
        "turnovers": build_half_table(
            df,
            {
                "Turnovers ganados": [code for code in df["code"].unique() if str(code).startswith("turnover_ganado_")] + ["line_rival_robado"] if not df.empty else [],
                "Turnovers perdidos": [code for code in df["code"].unique() if str(code).startswith("turnover_perdido_")] if not df.empty else [],
                "Ingresos a 22 rival": ["ingreso_22_rival"],
                "Pérdidas en campo propio": ["perdida_campo_propio"],
            },
            "Turnovers y territorialidad",
        ),
    }
    return tables



def build_breakdowns(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    if df.empty:
        empty = pd.DataFrame(columns=["Subcategoría", "Cantidad"])
        return {"penales_cometidos": empty, "penales_favor": empty, "perdidas": empty, "eventos_por_bloque": empty}

    penalties_committed = (
        df[df["code"].astype(str).str.startswith("penal_cometido_")]
        .groupby("subcategory", as_index=False)
        .size()
        .rename(columns={"subcategory": "Subcategoría", "size": "Cantidad"})
        .sort_values("Cantidad", ascending=False)
    )
    penalties_for = (
        df[df["code"].astype(str).str.startswith("penal_favor_")]
        .groupby("subcategory", as_index=False)
        .size()
        .rename(columns={"subcategory": "Subcategoría", "size": "Cantidad"})
        .sort_values("Cantidad", ascending=False)
    )
    losses = (
        df[df["code"].astype(str).str.startswith("turnover_perdido_")]
        .groupby("subcategory", as_index=False)
        .size()
        .rename(columns={"subcategory": "Subcategoría", "size": "Cantidad"})
        .sort_values("Cantidad", ascending=False)
    )
    by_block = (
        df.groupby("block_name", as_index=False)
        .size()
        .rename(columns={"block_name": "Bloque", "size": "Cantidad"})
        .sort_values("Cantidad", ascending=False)
    )
    return {
        "penales_cometidos": penalties_committed,
        "penales_favor": penalties_for,
        "perdidas": losses,
        "eventos_por_bloque": by_block,
    }



def prettify_events(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    cols = [c for c in DISPLAY_COLS if c in df.columns]
    nice = df[cols].rename(columns=DISPLAY_COLS).copy()
    return nice
