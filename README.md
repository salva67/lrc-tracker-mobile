# LRC Rugby Tracker · Streamlit App

App operativa para seguimiento de partidos de rugby del LRC, optimizada para **celular, tablet y escritorio**.

Permite:
- crear y editar partidos
- registrar eventos en vivo con botonera rápida
- calcular KPIs automáticos
- revisar tablas por tiempo (1T / 2T / Total)
- exportar resultados a Excel y CSV
- guardar el historial en SQLite local

## Qué cambió en esta versión mobile-first

La interfaz quedó pensada para uso en cancha:
- navegación simple por secciones: **Partido / Carga rápida / Resumen / Historial**
- sidebar colapsada por defecto
- botones más grandes
- carga persistente de **minuto + tiempo + zona + observación**
- ajustes rápidos de minuto (`-5`, `-1`, `+1`, `+5`)
- acceso rápido para pasar a **2T**
- vista de últimos eventos en formato compacto
- modo **Móvil / tablet** o **Escritorio**

## Estructura del proyecto

```text
lrc_rugby_tracker_app/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── data/
│   └── .gitkeep
├── exports/
│   └── .gitkeep
└── src/
    ├── __init__.py
    ├── analytics.py
    ├── catalogs.py
    ├── export_utils.py
    └── storage.py
```

## Funcionalidades principales

### 1. Partido
Carga y edición de:
- división
- rival
- fecha
- cancha
- torneo
- condición
- clima
- árbitro
- observador
- observaciones

### 2. Carga rápida
Dos formas de registrar:
- **botonera rápida** por grupos de eventos frecuentes
- **carga manual** por bloque y evento

Cada evento guarda:
- minuto
- tiempo
- zona
- evento
- observación

### 3. Resumen automático
Incluye, entre otros:
- % scrum propio
- % line propio
- robos de line rival
- penales cometidos
- penales a favor
- turnovers ganados y perdidos
- ingresos a 22 rival
- puntos a favor y en contra

### 4. Exportación
- Excel completo del partido
- CSV de eventos

## Instalación local

### Opción A: entorno virtual

```bash
python -m venv .venv
source .venv/bin/activate   # Linux / Mac
# .venv\Scripts\activate   # Windows
pip install -r requirements.txt
streamlit run app.py
```

### Opción B: instalación directa

```bash
pip install -r requirements.txt
streamlit run app.py
```

La app se abrirá en:

```text
http://localhost:8501
```

## Base de datos

La app usa SQLite local y crea automáticamente el archivo:

```text
data/lrc_tracker.db
```

Ese archivo está ignorado en `.gitignore` para no subir datos operativos al repositorio.

## Cómo subirlo a GitHub

```bash
git init
git add .
git commit -m "LRC Rugby Tracker mobile-first"
git branch -M main
git remote add origin <TU_REPO_GITHUB>
git push -u origin main
```

## Cómo desplegar en Streamlit Community Cloud

1. Subí el proyecto a GitHub.
2. Ingresá a Streamlit Community Cloud.
3. Elegí el repositorio.
4. Seleccioná la rama `main`.
5. Definí como archivo principal `app.py`.
6. Desplegá la app.

## Recomendación operativa

Para usarla en cancha conviene:
- un operador principal de carga
- usar la **botonera rápida** durante el partido
- corregir eventos con “Deshacer último evento” o borrado por ID
- revisar el resumen al entretiempo y al final
- desde celular, dejar la app en **modo Móvil / tablet**

## Próximas mejoras posibles

- login de usuarios
- historial por temporada
- dashboard acumulado por división
- comparativo entre rivales
- filtros por jugador o unidad (forwards / backs)
- sincronización a base remota en vez de SQLite
- exportación PDF para staff técnico

## Licencia

Uso interno / adaptable a necesidades del club.
