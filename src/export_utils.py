from __future__ import annotations

from io import BytesIO
from typing import Any, Dict

import pandas as pd

from src.analytics import prettify_events



def _metadata_df(match: Dict[str, Any]) -> pd.DataFrame:
    fields = [
        ("ID partido", match.get("id")),
        ("División", match.get("division")),
        ("Rival", match.get("rival")),
        ("Fecha", match.get("fecha")),
        ("Cancha", match.get("cancha")),
        ("Torneo", match.get("torneo")),
        ("Condición", match.get("condicion")),
        ("Clima", match.get("clima")),
        ("Árbitro", match.get("arbitro")),
        ("Observador", match.get("observador")),
        ("Observaciones", match.get("observaciones")),
        ("Creado", match.get("created_at")),
        ("Actualizado", match.get("updated_at")),
    ]
    return pd.DataFrame(fields, columns=["Campo", "Valor"])



def make_excel_export(
    match: Dict[str, Any],
    events_df: pd.DataFrame,
    kpis: Dict[str, Any],
    tables: Dict[str, pd.DataFrame],
    breakdowns: Dict[str, pd.DataFrame],
) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        _metadata_df(match).to_excel(writer, sheet_name="Partido", index=False)
        prettify_events(events_df).to_excel(writer, sheet_name="Eventos", index=False)

        pd.DataFrame(
            [{
                "Scrum %": kpis.get("scrum_pct", 0),
                "Line %": kpis.get("line_pct", 0),
                "Salidas %": kpis.get("kickoff_recovery_pct", 0),
                "Recepción %": kpis.get("reception_pct", 0),
                "Penales cometidos": kpis.get("penalties_committed", 0),
                "Penales a favor": kpis.get("penalties_for", 0),
                "Diferencial penales": kpis.get("penalty_diff", 0),
                "Turnovers ganados": kpis.get("turnovers_won", 0),
                "Turnovers perdidos": kpis.get("turnovers_lost", 0),
                "Ingresos a 22": kpis.get("entries_22", 0),
                "Puntos a favor": kpis.get("points_for", 0),
                "Puntos en contra": kpis.get("points_against", 0),
                "Diferencial puntos": kpis.get("points_diff", 0),
            }]
        ).to_excel(writer, sheet_name="Resumen", index=False)

        row_offset = 0
        for name, table in tables.items():
            title = table.attrs.get("title", name)
            table.to_excel(writer, sheet_name="Tablas", startrow=row_offset + 1, index=False)
            ws = writer.sheets["Tablas"]
            ws.cell(row=row_offset + 1, column=1).value = title
            row_offset += len(table) + 4

        row_offset = 0
        for name, table in breakdowns.items():
            table.to_excel(writer, sheet_name="Desgloses", startrow=row_offset + 1, index=False)
            ws = writer.sheets["Desgloses"]
            ws.cell(row=row_offset + 1, column=1).value = name.replace("_", " ").title()
            row_offset += len(table) + 4

        for sheet in writer.sheets.values():
            sheet.freeze_panes = "A2"
            for col in sheet.columns:
                max_len = 0
                letter = col[0].column_letter
                for cell in col:
                    try:
                        max_len = max(max_len, len(str(cell.value)))
                    except Exception:
                        pass
                sheet.column_dimensions[letter].width = min(max(max_len + 2, 12), 40)

    return output.getvalue()



def make_csv_export(events_df: pd.DataFrame) -> bytes:
    return prettify_events(events_df).to_csv(index=False).encode("utf-8-sig")
