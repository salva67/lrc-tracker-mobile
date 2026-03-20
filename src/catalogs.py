from __future__ import annotations

from typing import Dict, List

DIVISIONS = [
    "Plantel Superior",
    "Primera",
    "Intermedia",
    "Preintermedia",
    "M19",
    "M17",
    "M16",
    "Otra",
]

HALVES = ["1T", "2T", "ET", "Post"]

ZONES = [
    "Campo propio",
    "Mitad de cancha",
    "22 rival",
    "22 propia",
    "Salida de 22",
    "Zona roja rival",
    "Zona roja propia",
    "Sin especificar",
]

CONDITIONS = ["Local", "Visitante", "Neutral"]
WEATHER = ["Seco", "Lluvia", "Viento", "Calor", "Frío", "Mixto", "No informado"]

EVENT_CATALOG: List[Dict[str, object]] = [
    # Obtención
    {"code": "scrum_propio_ganado", "label": "Scrum propio ganado", "block": "Obtención", "category": "Scrum", "subcategory": "Ganado"},
    {"code": "scrum_propio_perdido", "label": "Scrum propio perdido", "block": "Obtención", "category": "Scrum", "subcategory": "Perdido"},
    {"code": "line_propio_ganado", "label": "Line propio ganado", "block": "Obtención", "category": "Line", "subcategory": "Ganado"},
    {"code": "line_propio_perdido", "label": "Line propio perdido", "block": "Obtención", "category": "Line", "subcategory": "Perdido"},
    {"code": "line_propio_torcido", "label": "Line propio torcido", "block": "Obtención", "category": "Line", "subcategory": "Torcido"},
    {"code": "line_rival_robado", "label": "Line rival robado", "block": "Obtención", "category": "Line rival", "subcategory": "Robado"},
    {"code": "salida_propia_recuperada", "label": "Salida propia recuperada", "block": "Obtención", "category": "Salidas", "subcategory": "Recuperada"},
    {"code": "salida_propia_perdida", "label": "Salida propia perdida", "block": "Obtención", "category": "Salidas", "subcategory": "Perdida"},
    {"code": "recepcion_salida_bien", "label": "Recepción de salida bien", "block": "Obtención", "category": "Recepción salida", "subcategory": "Bien"},
    {"code": "recepcion_salida_mal", "label": "Recepción de salida mal", "block": "Obtención", "category": "Recepción salida", "subcategory": "Mal"},
    # Pérdida de posesión
    {"code": "turnover_perdido_knockon", "label": "Pérdida - Knock on", "block": "Pérdida de posesión", "category": "Manejo", "subcategory": "Knock on"},
    {"code": "turnover_perdido_kick_no_recuperable", "label": "Pérdida - Kick no recuperable", "block": "Pérdida de posesión", "category": "Decisión", "subcategory": "Kick no recuperable"},
    {"code": "turnover_perdido_pase_forward", "label": "Pérdida - Pase forward", "block": "Pérdida de posesión", "category": "Manejo", "subcategory": "Pase forward"},
    {"code": "turnover_perdido_contacto", "label": "Pérdida - Contacto", "block": "Pérdida de posesión", "category": "Contacto", "subcategory": "Tackle/contacto"},
    {"code": "turnover_perdido_sale_campo", "label": "Pérdida - Sale de campo", "block": "Pérdida de posesión", "category": "Decisión", "subcategory": "Sale de campo"},
    {"code": "turnover_perdido_maul", "label": "Pérdida - Maul", "block": "Pérdida de posesión", "category": "Contacto", "subcategory": "Maul"},
    {"code": "turnover_perdido_ruck", "label": "Pérdida - Ruck", "block": "Pérdida de posesión", "category": "Contacto", "subcategory": "Ruck"},
    {"code": "turnover_perdido_mal_pase", "label": "Pérdida - Mal pase", "block": "Pérdida de posesión", "category": "Manejo", "subcategory": "Mal pase"},
    {"code": "turnover_perdido_pescada_rival", "label": "Pérdida - Pescada rival", "block": "Pérdida de posesión", "category": "Contacto", "subcategory": "Pescada rival"},
    {"code": "turnover_perdido_penal_sin_intencion", "label": "Pérdida - Penal sin intención", "block": "Pérdida de posesión", "category": "Infracción", "subcategory": "Penal sin intención"},
    {"code": "turnover_perdido_robada_mano", "label": "Pérdida - Robada de la mano", "block": "Pérdida de posesión", "category": "Contacto", "subcategory": "Robada de la mano"},
    {"code": "turnover_perdido_pase_rival", "label": "Pérdida - Pase a un rival", "block": "Pérdida de posesión", "category": "Decisión", "subcategory": "Pase a un rival"},
    {"code": "turnover_perdido_mala_salida", "label": "Pérdida - Mala salida", "block": "Pérdida de posesión", "category": "Decisión", "subcategory": "Mala salida"},
    {"code": "turnover_perdido_otro", "label": "Pérdida - Otro", "block": "Pérdida de posesión", "category": "Otros", "subcategory": "Otro"},
    # Disciplina
    {"code": "penal_cometido_retener", "label": "Penal cometido - Retener", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Retener"},
    {"code": "penal_cometido_tirarse_ruck", "label": "Penal cometido - Tirarse en ruck", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Tirarse en ruck"},
    {"code": "penal_cometido_entrar_costado", "label": "Penal cometido - Entrar de costado", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Entrar de costado"},
    {"code": "penal_cometido_mano_ruck", "label": "Penal cometido - Mano en ruck", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Mano en ruck"},
    {"code": "penal_cometido_derrumbe_maul", "label": "Penal cometido - Derrumbe de maul", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Derrumbe de maul"},
    {"code": "penal_cometido_scrum", "label": "Penal cometido - Scrum", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Scrum"},
    {"code": "penal_cometido_line", "label": "Penal cometido - Line", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Line"},
    {"code": "penal_cometido_offside", "label": "Penal cometido - Off-side", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Off-side"},
    {"code": "penal_cometido_inconducta", "label": "Penal cometido - Inconducta", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Inconducta"},
    {"code": "penal_cometido_tackle_alto", "label": "Penal cometido - Tackle alto", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Tackle alto"},
    {"code": "penal_cometido_no_sale", "label": "Penal cometido - Tackleador no sale", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Tackleador no sale"},
    {"code": "penal_cometido_carga_sin_pelota", "label": "Penal cometido - Carga sin pelota", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Carga sin pelota"},
    {"code": "penal_cometido_pantalla", "label": "Penal cometido - Pantalla", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Pantalla"},
    {"code": "penal_cometido_diez_yardas", "label": "Penal cometido - 10 yardas más", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "10 yardas más"},
    {"code": "penal_cometido_tackle_peligroso", "label": "Penal cometido - Tackle peligroso", "block": "Disciplina", "category": "Penales cometidos", "subcategory": "Tackle peligroso"},
    {"code": "penal_favor_kick_afuera", "label": "Penal a favor - Kick afuera", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Kick afuera"},
    {"code": "penal_favor_kick_adentro", "label": "Penal a favor - Kick adentro", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Kick adentro"},
    {"code": "penal_favor_palos_adentro", "label": "Penal a favor - Palos adentro", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Palos adentro"},
    {"code": "penal_favor_palos_afuera", "label": "Penal a favor - Palos afuera", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Palos afuera"},
    {"code": "penal_favor_jugado_rapido", "label": "Penal a favor - Jugado rápido", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Jugado rápido"},
    {"code": "penal_favor_jugado_normal", "label": "Penal a favor - Jugado normal", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Jugado normal"},
    {"code": "penal_favor_freekick_rapido", "label": "Penal a favor - Freekick rápido", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Freekick rápido"},
    {"code": "penal_favor_freekick_normal", "label": "Penal a favor - Freekick normal", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Freekick normal"},
    {"code": "penal_favor_scrum", "label": "Penal a favor - Scrum", "block": "Disciplina", "category": "Penales a favor", "subcategory": "Scrum"},
    # Recuperaciones
    {"code": "turnover_ganado_pescada", "label": "Turnover ganado - Pescada", "block": "Recuperación", "category": "Turnovers ganados", "subcategory": "Pescada"},
    {"code": "turnover_ganado_tackle", "label": "Turnover ganado - Tackle contacto", "block": "Recuperación", "category": "Turnovers ganados", "subcategory": "Tackle contacto"},
    {"code": "turnover_ganado_presion", "label": "Turnover ganado - Presión defensiva", "block": "Recuperación", "category": "Turnovers ganados", "subcategory": "Presión defensiva"},
    {"code": "turnover_ganado_contra_ruck", "label": "Turnover ganado - Contra ruck", "block": "Recuperación", "category": "Turnovers ganados", "subcategory": "Contra ruck"},
    {"code": "turnover_ganado_intercepcion", "label": "Turnover ganado - Intercepción", "block": "Recuperación", "category": "Turnovers ganados", "subcategory": "Intercepción"},
    # Territorialidad
    {"code": "ingreso_22_rival", "label": "Ingreso a 22 rival", "block": "Territorialidad", "category": "Ingresos", "subcategory": "Ingreso 22 rival"},
    {"code": "visita_22_con_puntos", "label": "Visita a 22 con puntos", "block": "Territorialidad", "category": "Visitas 22", "subcategory": "Con puntos"},
    {"code": "visita_22_sin_puntos", "label": "Visita a 22 sin puntos", "block": "Territorialidad", "category": "Visitas 22", "subcategory": "Sin puntos"},
    {"code": "perdida_campo_propio", "label": "Pérdida en campo propio", "block": "Territorialidad", "category": "Riesgo", "subcategory": "Pérdida campo propio"},
    {"code": "salida_22_exitosa", "label": "Salida de 22 exitosa", "block": "Territorialidad", "category": "Salidas de 22", "subcategory": "Exitosa"},
    # Puntos
    {"code": "try_favor", "label": "Puntos a favor - Try", "block": "Puntos", "category": "A favor", "subcategory": "Try", "points_for": 5},
    {"code": "conversion_favor", "label": "Puntos a favor - Conversión", "block": "Puntos", "category": "A favor", "subcategory": "Conversión", "points_for": 2},
    {"code": "penal_favor_puntos", "label": "Puntos a favor - Penal", "block": "Puntos", "category": "A favor", "subcategory": "Penal", "points_for": 3},
    {"code": "drop_favor", "label": "Puntos a favor - Drop", "block": "Puntos", "category": "A favor", "subcategory": "Drop", "points_for": 3},
    {"code": "try_contra", "label": "Puntos en contra - Try", "block": "Puntos", "category": "En contra", "subcategory": "Try", "points_against": 5},
    {"code": "conversion_contra", "label": "Puntos en contra - Conversión", "block": "Puntos", "category": "En contra", "subcategory": "Conversión", "points_against": 2},
    {"code": "penal_contra_puntos", "label": "Puntos en contra - Penal", "block": "Puntos", "category": "En contra", "subcategory": "Penal", "points_against": 3},
    {"code": "drop_contra", "label": "Puntos en contra - Drop", "block": "Puntos", "category": "En contra", "subcategory": "Drop", "points_against": 3},
]

EVENT_BY_CODE: Dict[str, Dict[str, object]] = {item["code"]: item for item in EVENT_CATALOG}
BLOCKS = sorted({str(item["block"]) for item in EVENT_CATALOG})

QUICK_EVENT_CODES = [
    "scrum_propio_ganado",
    "scrum_propio_perdido",
    "line_propio_ganado",
    "line_propio_perdido",
    "line_rival_robado",
    "recepcion_salida_bien",
    "recepcion_salida_mal",
    "turnover_perdido_knockon",
    "turnover_ganado_pescada",
    "penal_cometido_offside",
    "penal_cometido_tirarse_ruck",
    "ingreso_22_rival",
]


def get_event(code: str) -> Dict[str, object]:
    return EVENT_BY_CODE[code]



def get_events_for_block(block: str) -> List[Dict[str, object]]:
    return [item for item in EVENT_CATALOG if item["block"] == block]



def get_event_label(code: str) -> str:
    return str(EVENT_BY_CODE[code]["label"])
