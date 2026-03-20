from __future__ import annotations

from datetime import date
from typing import Dict, Optional

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import build_breakdowns, build_kpis, build_summary_tables, events_to_df, prettify_events
from src.catalogs import (
    BLOCKS,
    CONDITIONS,
    DIVISIONS,
    EVENT_CATALOG,
    HALVES,
    QUICK_EVENT_CODES,
    WEATHER,
    ZONES,
    get_event,
    get_events_for_block,
)
from src.export_utils import make_csv_export, make_excel_export
from src.storage import (
    add_event,
    create_match,
    delete_event,
    delete_match,
    get_match,
    init_db,
    list_events,
    list_matches,
    update_match,
)

st.set_page_config(
    page_title="LRC Tracker Rugby",
    page_icon="🏉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_db()

EVENTS_BY_BLOCK = {
    block: [str(item["code"]) for item in get_events_for_block(block)]
    for block in BLOCKS
}

MOBILE_BLOCK_ORDER = [
    "Obtención",
    "Disciplina",
    "Pérdida de posesión",
    "Recuperación",
    "Territorialidad",
    "Puntos",
]

BUTTON_GROUPS = {
    "Favoritos": QUICK_EVENT_CODES,
    "Obtención": [
        "scrum_propio_ganado",
        "scrum_propio_perdido",
        "line_propio_ganado",
        "line_propio_perdido",
        "line_rival_robado",
        "recepcion_salida_bien",
        "recepcion_salida_mal",
        "salida_propia_recuperada",
        "salida_propia_perdida",
    ],
    "Disciplina": [
        "penal_cometido_offside",
        "penal_cometido_tirarse_ruck",
        "penal_cometido_tackle_alto",
        "penal_cometido_scrum",
        "penal_cometido_line",
        "penal_favor_kick_afuera",
        "penal_favor_kick_adentro",
        "penal_favor_scrum",
        "penal_favor_jugado_rapido",
    ],
    "Pérdidas y recuperaciones": [
        "turnover_perdido_knockon",
        "turnover_perdido_mal_pase",
        "turnover_perdido_contacto",
        "turnover_perdido_ruck",
        "turnover_ganado_pescada",
        "turnover_ganado_tackle",
        "turnover_ganado_presion",
        "turnover_ganado_contra_ruck",
        "turnover_ganado_intercepcion",
    ],
    "Territorialidad y puntos": [
        "ingreso_22_rival",
        "visita_22_con_puntos",
        "visita_22_sin_puntos",
        "perdida_campo_propio",
        "salida_22_exitosa",
        "try_favor",
        "penal_favor_puntos",
        "try_contra",
        "penal_contra_puntos",
    ],
}


st.markdown(
    """
<style>
div.stButton > button {
    min-height: 3.1rem;
    font-weight: 600;
    border-radius: 0.8rem;
}

[data-testid="stMetricValue"] {
    font-size: 1.5rem;
}

[data-testid="stMetricDelta"] {
    font-size: 0.9rem;
}

.block-card {
    padding: 0.85rem 1rem;
    border: 1px solid rgba(49, 51, 63, 0.12);
    border-radius: 0.9rem;
    background: rgba(10, 124, 47, 0.03);
    margin-bottom: 0.75rem;
}

.event-chip {
    padding: 0.55rem 0.75rem;
    border-left: 4px solid #0A7C2F;
    background: rgba(10, 124, 47, 0.04);
    border-radius: 0.55rem;
    margin-bottom: 0.5rem;
}

.small-muted {
    color: #5b6470;
    font-size: 0.9rem;
}
</style>
""",
    unsafe_allow_html=True,
)


def ensure_state() -> None:
    defaults = {
        "active_match_id": None,
        "live_minute": 0,
        "live_half": "1T",
        "live_zone": "Mitad de cancha",
        "live_note": "",
        "ui_mode": "Móvil / tablet",
        "pending_note_reset": False,
        "pending_half_set": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


ensure_state()


def format_match_label(match: Dict) -> str:
    fecha = match.get("fecha") or "sin fecha"
    rival = match.get("rival") or "sin rival"
    division = match.get("division") or "sin división"
    return f"#{match['id']} | {fecha} | {division} vs {rival}"



def active_match() -> Optional[Dict]:
    match_id = st.session_state.get("active_match_id")
    if match_id:
        return get_match(int(match_id))
    return None



def current_events_df() -> pd.DataFrame:
    match = active_match()
    if not match:
        return pd.DataFrame()
    return events_to_df(list_events(int(match["id"])))



def is_mobile_mode() -> bool:
    return st.session_state.get("ui_mode", "Móvil / tablet") == "Móvil / tablet"



def set_minute(new_value: int) -> None:
    st.session_state.live_minute = max(0, min(120, int(new_value)))



def shift_minute(delta: int) -> None:
    set_minute(st.session_state.get("live_minute", 0) + delta)



def clear_live_note() -> None:
    st.session_state.live_note = ""



def sync_live_context_from_widgets() -> None:
    if "minute_widget" in st.session_state:
        set_minute(int(st.session_state.minute_widget))
    if "half_widget" in st.session_state:
        st.session_state.live_half = str(st.session_state.half_widget)
    if "zone_widget" in st.session_state:
        st.session_state.live_zone = str(st.session_state.zone_widget)
    if "note_widget" in st.session_state:
        st.session_state.live_note = str(st.session_state.note_widget)



def apply_pending_widget_actions() -> None:
    if st.session_state.pop("pending_note_reset", False):
        st.session_state.live_note = ""
        st.session_state["note_widget"] = ""

    pending_half = st.session_state.pop("pending_half_set", None)
    if pending_half:
        st.session_state.live_half = str(pending_half)
        st.session_state["half_widget"] = str(pending_half)



def register_event(code: str, minute: int, half: str, zone: str, observation: str) -> None:
    match = active_match()
    if not match:
        st.error("Primero creá o seleccioná un partido.")
        return
    event = get_event(code)
    payload = {
        "minute": int(minute),
        "half": half,
        "zone": zone,
        "code": event["code"],
        "label": event["label"],
        "block_name": event["block"],
        "category": event["category"],
        "subcategory": event["subcategory"],
        "observation": observation.strip(),
        "points_for": int(event.get("points_for", 0) or 0),
        "points_against": int(event.get("points_against", 0) or 0),
    }
    add_event(int(match["id"]), payload)
    st.session_state.live_note = ""
    st.session_state.pending_note_reset = True
    st.toast(f"Evento registrado: {event['label']}")



def render_event_buttons(codes: list[str], prefix: str) -> None:
    buttons_per_row = 2 if is_mobile_mode() else 3
    cols = st.columns(buttons_per_row)
    for idx, code in enumerate(codes):
        event = get_event(code)
        with cols[idx % buttons_per_row]:
            if st.button(
                str(event["label"]),
                key=f"{prefix}_{code}",
                use_container_width=True,
            ):
                register_event(
                    code,
                    int(st.session_state.live_minute),
                    str(st.session_state.live_half),
                    str(st.session_state.live_zone),
                    str(st.session_state.live_note),
                )
                st.rerun()



def render_recent_events(events_df: pd.DataFrame) -> None:
    st.markdown("### Últimos eventos")
    if events_df.empty:
        st.info("Todavía no hay eventos cargados.")
        return

    nice = prettify_events(events_df.head(8))
    for _, row in nice.iterrows():
        obs = row.get("Observación", "")
        obs_text = f"<div class='small-muted'>{obs}</div>" if pd.notna(obs) and str(obs).strip() else ""
        st.markdown(
            f"""
<div class="event-chip">
    <strong>{row.get('Minuto', '-')}’ · {row.get('Tiempo', '-')}</strong> · {row.get('Evento', '-')}
    <div class="small-muted">{row.get('Bloque', '-')} · {row.get('Zona', '-')}</div>
    {obs_text}
</div>
""",
            unsafe_allow_html=True,
        )

    with st.expander("Ver tabla completa de eventos"):
        st.dataframe(prettify_events(events_df), use_container_width=True, hide_index=True)



def render_match_selector() -> None:
    st.sidebar.title("🏉 LRC Tracker Rugby")
    st.sidebar.caption("Versión mobile-first para cancha")

    matches = list_matches()
    labels = [format_match_label(m) for m in matches]
    label_to_id = {format_match_label(m): m["id"] for m in matches}

    if st.sidebar.button("➕ Nuevo partido", use_container_width=True):
        st.session_state.active_match_id = None

    current_id = st.session_state.get("active_match_id")
    selected_index = 0
    if current_id and labels:
        for i, lbl in enumerate(labels, start=1):
            if label_to_id[lbl] == current_id:
                selected_index = i
                break

    selected_label = st.sidebar.selectbox(
        "Partidos guardados",
        options=["(sin seleccionar)"] + labels,
        index=selected_index,
    )
    if selected_label != "(sin seleccionar)":
        st.session_state.active_match_id = int(label_to_id[selected_label])

    st.sidebar.radio(
        "Interfaz",
        options=["Móvil / tablet", "Escritorio"],
        key="ui_mode",
    )

    match = active_match()
    if match:
        st.sidebar.success(f"Activo: {match['division']} vs {match['rival']}")
        st.sidebar.write(f"Fecha: {match['fecha']}")
        st.sidebar.write(
            f"Eventos: {next((m['n_events'] for m in matches if m['id'] == match['id']), 0)}"
        )
    else:
        st.sidebar.info("No hay partido activo.")

    st.sidebar.markdown("---")
    st.sidebar.write("**Flujo sugerido**")
    st.sidebar.write("1. Crear partido")
    st.sidebar.write("2. Registrar eventos")
    st.sidebar.write("3. Revisar resumen")
    st.sidebar.write("4. Exportar")



def render_header(match: Optional[Dict]) -> None:
    st.title("Planilla operativa LRC 2026")
    st.caption("Carga rápida en vivo, resumen automático y exportación.")
    if match:
        st.markdown(
            f"""
<div class="block-card">
    <strong>{match.get('division', '-')} vs {match.get('rival', '-')}</strong><br/>
    <span class="small-muted">{match.get('fecha', '-') } · {match.get('condicion', '-') } · {match.get('cancha', '-') }</span>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        st.info("Todavía no hay un partido activo. Empezá por la sección Partido.")



def render_match_page(match: Optional[Dict]) -> None:
    st.subheader("Datos del partido")
    current = match or {}

    with st.form("match_form"):
        division = st.selectbox(
            "División",
            DIVISIONS,
            index=DIVISIONS.index(current.get("division")) if current.get("division") in DIVISIONS else 0,
        )
        rival = st.text_input("Rival", value=current.get("rival", ""))
        fecha_default = pd.to_datetime(current.get("fecha")).date() if current.get("fecha") else date.today()
        fecha = st.date_input("Fecha", value=fecha_default)

        cancha = st.text_input("Cancha", value=current.get("cancha", ""))
        torneo = st.text_input("Torneo", value=current.get("torneo", ""))
        condicion = st.selectbox(
            "Condición",
            CONDITIONS,
            index=CONDITIONS.index(current.get("condicion")) if current.get("condicion") in CONDITIONS else 0,
        )
        clima = st.selectbox(
            "Clima",
            WEATHER,
            index=WEATHER.index(current.get("clima")) if current.get("clima") in WEATHER else 0,
        )
        arbitro = st.text_input("Árbitro", value=current.get("arbitro", ""))
        observador = st.text_input("Observador", value=current.get("observador", ""))
        observaciones = st.text_area(
            "Observaciones generales",
            value=current.get("observaciones", ""),
            height=100,
        )

        payload = {
            "division": division,
            "rival": rival.strip(),
            "fecha": fecha.isoformat(),
            "cancha": cancha.strip(),
            "torneo": torneo.strip(),
            "condicion": condicion,
            "clima": clima,
            "arbitro": arbitro.strip(),
            "observador": observador.strip(),
            "observaciones": observaciones.strip(),
        }

        save = st.form_submit_button("💾 Guardar partido", use_container_width=True)
        if save:
            if not payload["rival"]:
                st.error("Ingresá al menos el rival.")
            elif match:
                update_match(int(match["id"]), payload)
                st.success("Partido actualizado.")
                st.rerun()
            else:
                new_id = create_match(payload)
                st.session_state.active_match_id = new_id
                st.success("Partido creado y activado.")
                st.rerun()



def render_live_context(match: Dict, events_df: pd.DataFrame) -> None:
    apply_pending_widget_actions()
    kpis = build_kpis(events_df)
    c1, c2 = st.columns(2)
    c1.metric("Puntos", f"{kpis['points_for']} - {kpis['points_against']}")
    c2.metric("Eventos", len(events_df))

    c3, c4 = st.columns(2)
    c3.metric("Penales", kpis["penalties_committed"], delta=kpis["penalty_diff"])
    c4.metric("Turnovers ganados", kpis["turnovers_won"], delta=-kpis["turnovers_lost"])

    st.markdown("### Contexto de carga")
    st.number_input(
        "Minuto",
        min_value=0,
        max_value=120,
        step=1,
        key="minute_widget",
        value=int(st.session_state.live_minute),
        on_change=sync_live_context_from_widgets,
    )

    step_cols = st.columns(4)
    if step_cols[0].button("-5", use_container_width=True):
        shift_minute(-5)
        st.rerun()
    if step_cols[1].button("-1", use_container_width=True):
        shift_minute(-1)
        st.rerun()
    if step_cols[2].button("+1", use_container_width=True):
        shift_minute(1)
        st.rerun()
    if step_cols[3].button("+5", use_container_width=True):
        shift_minute(5)
        st.rerun()

    st.radio(
        "Tiempo",
        options=HALVES,
        horizontal=True,
        key="half_widget",
        index=HALVES.index(st.session_state.live_half),
        on_change=sync_live_context_from_widgets,
    )
    st.selectbox(
        "Zona",
        ZONES,
        key="zone_widget",
        index=ZONES.index(st.session_state.live_zone) if st.session_state.live_zone in ZONES else 0,
        on_change=sync_live_context_from_widgets,
    )
    st.text_input(
        "Observación corta",
        key="note_widget",
        value=st.session_state.live_note,
        on_change=sync_live_context_from_widgets,
        placeholder="Ej: mala limpieza, presión rival, jugada preparada...",
    )
    utility_cols = st.columns(2)
    if utility_cols[0].button("🧹 Limpiar observación", use_container_width=True):
        clear_live_note()
        st.session_state.pending_note_reset = True
        st.rerun()
    if utility_cols[1].button("🔁 Pasar a 2T", use_container_width=True):
        st.session_state.pending_half_set = "2T"
        st.rerun()



def render_live_page(match: Optional[Dict]) -> None:
    st.subheader("Carga rápida en vivo")
    if not match:
        st.warning("Primero creá o seleccioná un partido en la sección Partido.")
        return

    events_df = current_events_df()
    render_live_context(match, events_df)

    st.markdown("### Botonera rápida")
    for title, codes in BUTTON_GROUPS.items():
        with st.expander(title, expanded=(title == "Favoritos")):
            render_event_buttons(codes, prefix=title.lower().replace(" ", "_"))

    with st.expander("Carga manual por bloque"):
        selected_block = st.selectbox("Bloque", BLOCKS, key="manual_block")
        block_events = get_events_for_block(selected_block)
        event_labels = {str(e["label"]): str(e["code"]) for e in block_events}
        selected_label = st.selectbox("Evento", list(event_labels.keys()), key="manual_event")
        if st.button("Registrar evento manual", type="primary", use_container_width=True):
            register_event(
                event_labels[selected_label],
                int(st.session_state.live_minute),
                str(st.session_state.live_half),
                str(st.session_state.live_zone),
                str(st.session_state.live_note),
            )
            st.rerun()

    st.markdown("### Correcciones rápidas")
    if events_df.empty:
        st.info("No hay eventos cargados todavía.")
    else:
        latest_event_id = int(events_df.iloc[0]["id"])
        fix_cols = st.columns(2)
        if fix_cols[0].button("↩️ Deshacer último evento", use_container_width=True):
            delete_event(latest_event_id)
            st.warning("Último evento eliminado.")
            st.rerun()
        delete_id = fix_cols[1].selectbox(
            "Eliminar por ID",
            options=[int(x) for x in events_df["id"].tolist()],
            key="delete_event_id",
        )
        if st.button("🗑️ Eliminar evento seleccionado", use_container_width=True):
            delete_event(int(delete_id))
            st.warning(f"Evento {delete_id} eliminado.")
            st.rerun()

    render_recent_events(events_df)



def render_summary_page(match: Optional[Dict]) -> None:
    st.subheader("Resumen automático")
    if not match:
        st.warning("No hay partido activo.")
        return

    events_df = current_events_df()
    if events_df.empty:
        st.info("Todavía no hay eventos cargados para este partido.")
        return

    kpis = build_kpis(events_df)
    tables = build_summary_tables(events_df)
    breakdowns = build_breakdowns(events_df)

    row1 = st.columns(2 if is_mobile_mode() else 4)
    row1[0].metric("Scrum %", f"{kpis['scrum_pct']}%", delta=f"G {kpis['scrum_won']} / P {kpis['scrum_lost']}")
    row1[1].metric("Line %", f"{kpis['line_pct']}%", delta=f"Robos {kpis['line_steals']}")
    if not is_mobile_mode():
        row1[2].metric("Recepción %", f"{kpis['reception_pct']}%")
        row1[3].metric("Salidas %", f"{kpis['kickoff_recovery_pct']}%")
    else:
        row2 = st.columns(2)
        row2[0].metric("Recepción %", f"{kpis['reception_pct']}%")
        row2[1].metric("Salidas %", f"{kpis['kickoff_recovery_pct']}%")

    row3 = st.columns(2 if is_mobile_mode() else 4)
    row3[0].metric("Penales cometidos", kpis["penalties_committed"], delta=kpis["penalty_diff"])
    row3[1].metric("Turnovers ganados", kpis["turnovers_won"], delta=-kpis["turnovers_lost"])
    if not is_mobile_mode():
        row3[2].metric("Ingresos a 22", kpis["entries_22"])
        row3[3].metric("Puntos", f"{kpis['points_for']} - {kpis['points_against']}", delta=kpis["points_diff"])
    else:
        row4 = st.columns(2)
        row4[0].metric("Ingresos a 22", kpis["entries_22"])
        row4[1].metric("Puntos", f"{kpis['points_for']} - {kpis['points_against']}", delta=kpis["points_diff"])

    st.markdown("### Tablas operativas")
    for key in ["obtencion", "disciplina", "turnovers"]:
        title = tables[key].attrs.get("title", key)
        with st.expander(title, expanded=(key == "obtencion")):
            st.dataframe(tables[key], use_container_width=True, hide_index=True)

    st.markdown("### Gráficos")
    df_block = breakdowns["eventos_por_bloque"]
    if not df_block.empty:
        fig_block = px.bar(df_block, x="Bloque", y="Cantidad", title="Eventos por bloque")
        st.plotly_chart(fig_block, use_container_width=True)

    chart_cols = st.columns(1 if is_mobile_mode() else 2)
    losses = breakdowns["perdidas"]
    if not losses.empty:
        fig_losses = px.bar(losses, x="Subcategoría", y="Cantidad", title="Pérdidas de posesión")
        fig_losses.update_layout(xaxis_tickangle=-35)
        chart_cols[0].plotly_chart(fig_losses, use_container_width=True)

    pc = breakdowns["penales_cometidos"]
    pf = breakdowns["penales_favor"]
    if not is_mobile_mode():
        if not pc.empty:
            fig_pc = px.bar(pc, x="Subcategoría", y="Cantidad", title="Penales cometidos por causa")
            fig_pc.update_layout(xaxis_tickangle=-35)
            chart_cols[1].plotly_chart(fig_pc, use_container_width=True)
        if not pf.empty:
            fig_pf = px.bar(pf, x="Subcategoría", y="Cantidad", title="Penales a favor por resolución")
            fig_pf.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig_pf, use_container_width=True)
    else:
        if not pc.empty:
            fig_pc = px.bar(pc, x="Subcategoría", y="Cantidad", title="Penales cometidos por causa")
            fig_pc.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig_pc, use_container_width=True)
        if not pf.empty:
            fig_pf = px.bar(pf, x="Subcategoría", y="Cantidad", title="Penales a favor por resolución")
            fig_pf.update_layout(xaxis_tickangle=-35)
            st.plotly_chart(fig_pf, use_container_width=True)



def render_history_page(match: Optional[Dict]) -> None:
    st.subheader("Historial y exportación")
    matches = list_matches()
    history_df = pd.DataFrame(matches)
    if history_df.empty:
        st.info("Todavía no hay partidos guardados.")
    else:
        show_cols = [
            c
            for c in [
                "id",
                "fecha",
                "division",
                "rival",
                "cancha",
                "torneo",
                "condicion",
                "n_events",
                "updated_at",
            ]
            if c in history_df.columns
        ]
        st.dataframe(history_df[show_cols], use_container_width=True, hide_index=True)

    if not match:
        st.info("Seleccioná un partido para exportarlo o borrarlo.")
        return

    st.markdown("### Exportar partido activo")
    events_df = current_events_df()
    kpis = build_kpis(events_df)
    tables = build_summary_tables(events_df)
    breakdowns = build_breakdowns(events_df)
    excel_bytes = make_excel_export(match, events_df, kpis, tables, breakdowns)
    csv_bytes = make_csv_export(events_df)
    filename_base = f"lrc_{match.get('fecha','sin_fecha')}_{(match.get('rival') or 'sin_rival').replace(' ', '_').lower()}"

    e1, e2 = st.columns(2)
    e1.download_button(
        "⬇️ Descargar Excel",
        data=excel_bytes,
        file_name=f"{filename_base}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
    e2.download_button(
        "⬇️ Descargar CSV",
        data=csv_bytes,
        file_name=f"{filename_base}_eventos.csv",
        mime="text/csv",
        use_container_width=True,
    )

    with st.expander("Eliminar partido activo"):
        confirm_delete = st.checkbox("Confirmo que quiero borrar el partido activo y todos sus eventos")
        if st.button("🗑️ Borrar partido activo", disabled=not confirm_delete, use_container_width=True):
            delete_match(int(match["id"]))
            st.session_state.active_match_id = None
            st.success("Partido eliminado.")
            st.rerun()


render_match_selector()
match = active_match()
render_header(match)

page = st.radio(
    "Ir a",
    options=["Partido", "Carga rápida", "Resumen", "Historial"],
    horizontal=not is_mobile_mode(),
    label_visibility="collapsed",
)

if page == "Partido":
    render_match_page(match)
elif page == "Carga rápida":
    render_live_page(match)
elif page == "Resumen":
    render_summary_page(match)
else:
    render_history_page(match)
