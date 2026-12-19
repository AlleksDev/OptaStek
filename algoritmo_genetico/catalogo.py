"""
Base de Conocimientos y Catálogo de Tecnologías de OptaStek.
Integra métricas reales extraídas de los datasets del proyecto:
- data/bestofjs.csv (estrellas en GitHub, fecha de último commit, crecimiento mensual, URL, descripción)
- data/stateofjs.json y data/testing.json (ratios reales de uso, interés, retención y positividad)
- data/stackoverflow_survey_stats.json (49,191 desarrolladores: uso real, demanda futura y admiración)
"""

import csv
import json
import math
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SNAPSHOT_DATE = datetime(2026, 4, 10)


@dataclass
class TecnologiaInfo:
    id_gen: int
    categoria_idx: int
    categoria: str
    nombre: str
    ecosistema: str  # react, vue, angular, svelte, agnostic_fe, node, python, java, go, dotnet, ruby, php, sql, nosql_doc, nosql_kv, search, graph, cloud, none
    lenguaje: str
    descripcion: str = ""
    url: str = ""
    # Métricas normalizadas [0, 1] calculadas desde los datasets
    popularidad: float = 0.5
    mantenimiento: float = 0.5
    talento: float = 0.5
    tendencia: float = 0.5
    seguridad: float = 0.8
    # Datos crudos de respaldo / auditoría del dataset
    estrellas_github: int = 0
    ultimo_commit: str = "2026-03-15"
    dias_ultimo_commit: int = 25
    crecimiento_mensual: float = 0.0
    so_usada: int = 0
    so_quiere: int = 0
    so_admira: int = 0
    frecuencia_releases: float = 10.0  # releases por año
    ratio_issues_cerrados: float = 0.82
    vulnerabilidades_conocidas: int = 0
    # Perfil de memoria (Variables a optimizar.md)
    ram_idle_mb: float = 0.0
    ram_por_usuario_mb: float = 0.0
    heap_idle_kb: float = 0.0
    heap_por_componente_kb: float = 0.0
    # Capacidades técnicas que aporta al stack
    capacidades: Set[str] = field(default_factory=set)
    # Afinidad con tipos de sistema
    afinidad_sistemas: Set[str] = field(default_factory=set)
    fuente_datos: str = "Dataset Integrado"
    icono_url: str = ""
    color_marca: str = "#38bdf8"

    def to_dict(self) -> Dict:
        return {
            "id_gen": self.id_gen,
            "categoria_idx": self.categoria_idx,
            "categoria": self.categoria,
            "nombre": self.nombre,
            "ecosistema": self.ecosistema,
            "lenguaje": self.lenguaje,
            "descripcion": self.descripcion,
            "url": self.url,
            "icono_url": self.icono_url,
            "color_marca": self.color_marca,
            "popularidad": round(self.popularidad, 4),
            "mantenimiento": round(self.mantenimiento, 4),
            "talento": round(self.talento, 4),
            "tendencia": round(self.tendencia, 4),
            "seguridad": round(self.seguridad, 4),
            "estrellas_github": self.estrellas_github,
            "ultimo_commit": self.ultimo_commit,
            "dias_ultimo_commit": self.dias_ultimo_commit,
            "crecimiento_mensual": self.crecimiento_mensual,
            "so_usada": self.so_usada,
            "so_quiere": self.so_quiere,
            "so_admira": self.so_admira,
            "vulnerabilidades_conocidas": self.vulnerabilidades_conocidas,
            "ram_idle_mb": self.ram_idle_mb,
            "ram_por_usuario_mb": self.ram_por_usuario_mb,
            "heap_idle_kb": self.heap_idle_kb,
            "heap_por_componente_kb": self.heap_por_componente_kb,
            "capacidades": sorted(list(self.capacidades)),
            "fuente_datos": self.fuente_datos,
        }


NOMBRES_CATEGORIAS: List[str] = [
    "Framework Frontend",         # 0
    "Gestión de Estado",          # 1
    "Librería UI",                # 2
    "Routing",                    # 3
    "Data Fetching",              # 4
    "Tecnología Backend",         # 5
    "ORM / Datos",                # 6
    "Autenticación",              # 7
    "Validación",                 # 8
    "Logging y Monitoreo",        # 9
    "Base de Datos",              # 10
    "Plataforma Cloud",           # 11
    "Visualización / Gráficas",   # 12 (Opcional: 0 = No requerida)
    "Tiempo Real / WebSockets",   # 13 (Opcional: 0 = No requerida)
    "Cola de Mensajes / Async",   # 14 (Opcional: 0 = No requerida)
    "Testing y QA",               # 15 (Opcional: 0 = No requerida)
]

CAPAS_INFO = [
    {"idx": 0, "nombre": "Framework Frontend", "grupo": "Frontend", "opcional": False},
    {"idx": 1, "nombre": "Gestión de Estado", "grupo": "Frontend", "opcional": False},
    {"idx": 2, "nombre": "Librería UI", "grupo": "Frontend", "opcional": False},
    {"idx": 3, "nombre": "Routing", "grupo": "Frontend", "opcional": False},
    {"idx": 4, "nombre": "Data Fetching", "grupo": "Frontend", "opcional": False},
    {"idx": 5, "nombre": "Tecnología Backend", "grupo": "Backend", "opcional": False},
    {"idx": 6, "nombre": "ORM / Datos", "grupo": "Backend", "opcional": False},
    {"idx": 7, "nombre": "Autenticación", "grupo": "Backend", "opcional": False},
    {"idx": 8, "nombre": "Validación", "grupo": "Backend", "opcional": False},
    {"idx": 9, "nombre": "Logging y Monitoreo", "grupo": "Backend", "opcional": False},
    {"idx": 10, "nombre": "Base de Datos", "grupo": "Infraestructura", "opcional": False},
    {"idx": 11, "nombre": "Plataforma Cloud", "grupo": "Infraestructura", "opcional": False},
    {"idx": 12, "nombre": "Visualización / Gráficas", "grupo": "Módulos Opcionales", "opcional": True},
    {"idx": 13, "nombre": "Tiempo Real / WebSockets", "grupo": "Módulos Opcionales", "opcional": True},
    {"idx": 14, "nombre": "Cola de Mensajes / Async", "grupo": "Módulos Opcionales", "opcional": True},
    {"idx": 15, "nombre": "Testing y QA", "grupo": "Módulos Opcionales", "opcional": True},
]


def _cargar_datasets_crudos() -> Tuple[Dict, Dict, Dict, Dict]:
    """Carga bestofjs.csv, stateofjs.json, testing.json y stackoverflow_survey_stats.json."""
    bojs_map: Dict[str, Dict] = {}
    bojs_path = os.path.join(DATA_DIR, "bestofjs.csv")
    if os.path.exists(bojs_path):
        with open(bojs_path, "r", encoding="utf-8", errors="replace") as f:
            for row in csv.DictReader(f):
                key = row["name"].strip().lower()
                bojs_map[key] = row

    sojs_map: Dict[str, Dict] = {}
    for fname in ("stateofjs.json", "testing.json", "stateofjsbe.json"):
        fpath = os.path.join(DATA_DIR, fname)
        if os.path.exists(fpath):
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                raw = json.load(f)
                if raw and isinstance(raw, list) and "data" in raw[0]:
                    data_node = raw[0]["data"]
                    if isinstance(data_node, list):
                        for item in data_node:
                            item_id = item.get("id", "").lower()
                            name_clean = (item.get("entity", {}).get("nameClean") or "").lower()
                            resp = item.get("responses", {})
                            curr = resp.get("currentEdition")
                            if not curr and "allEditions" in resp and resp["allEditions"]:
                                curr = resp["allEditions"][-1]
                            ratios = (curr or {}).get("ratios", {})
                            info = {
                                "ratios": ratios,
                                "url": item.get("entity", {}).get("homepage", {}).get("url", ""),
                                "description": item.get("entity", {}).get("descriptionClean", ""),
                            }
                            if item_id:
                                sojs_map[item_id] = info
                            if name_clean:
                                sojs_map[name_clean] = info
                    elif isinstance(data_node, dict):
                        editions = data_node.get("prenormalized", {}).get("allEditions", [])
                        if editions:
                            for b in editions[-1].get("buckets", []):
                                b_id = (b.get("id") or "").lower()
                                ent = b.get("entity") or {}
                                name_clean = (ent.get("nameClean") or "").lower()
                                pct = float(b.get("percentageSurvey") or 0.0) / 100.0
                                info = {
                                    "ratios": {"usage": max(0.05, pct * 10), "interest": 0.55, "retention": 0.78, "awareness": 0.35},
                                    "url": ent.get("homepage", {}).get("url", ""),
                                    "description": ent.get("descriptionClean", ""),
                                }
                                if b_id and b_id != "other_answers" and b_id not in sojs_map:
                                    sojs_map[b_id] = info
                                if name_clean and name_clean not in sojs_map:
                                    sojs_map[name_clean] = info

    so_stats: Dict = {"total_rows": 0, "category_respondents": {}, "items": {}}
    so_path = os.path.join(DATA_DIR, "stackoverflow_survey_stats.json")
    if os.path.exists(so_path):
        with open(so_path, "r", encoding="utf-8", errors="replace") as f:
            so_stats = json.load(f)

    dataset_summary = {
        "bestofjs_count": len(bojs_map),
        "stateofjs_count": len(sojs_map),
        "stackoverflow_respondents": so_stats.get("total_rows", 0),
        "stackoverflow_categories": so_stats.get("category_respondents", {}),
    }
    return bojs_map, sojs_map, so_stats, dataset_summary


# Definición declarativa de las tecnologías por categoría con sus llaves de cruce hacia los 3 datasets
_DEFINICION_CATALOGO: Dict[int, List[Dict]] = {
    # 0: Framework Frontend (1..12)
    0: [
        {"nombre": "React", "eco": "react", "lang": "TypeScript/JS", "bojs": "react", "sojs": "react", "so": ("Webframe", "React"),
         "heap_kb": 42, "heap_comp": 1.8, "rel": 8, "iss": 0.86, "vuln": 0, "caps": {"typescript", "soporte_offline"}, "sys": {"e-commerce", "saas", "red_social", "dashboard", "crm", "marketplace", "productividad"}},
        {"nombre": "Next.js", "eco": "react", "lang": "TypeScript/JS", "bojs": "next.js", "sojs": "nextjs", "so": ("Webframe", "Next.js"),
         "heap_kb": 85, "heap_comp": 2.1, "rel": 14, "iss": 0.84, "vuln": 1, "caps": {"ssr", "typescript", "alta_disponibilidad", "autenticacion_oauth"}, "sys": {"e-commerce", "saas", "marketplace", "blog", "educativo"}},
        {"nombre": "Vue.js", "eco": "vue", "lang": "TypeScript/JS", "bojs": "vue.js", "sojs": "vuejs", "so": ("Webframe", "Vue.js"),
         "heap_kb": 34, "heap_comp": 1.4, "rel": 10, "iss": 0.89, "vuln": 0, "caps": {"typescript", "soporte_offline"}, "sys": {"e-commerce", "crm", "productividad", "educativo", "tickets", "dashboard"}},
        {"nombre": "Nuxt", "eco": "vue", "lang": "TypeScript/JS", "bojs": "nuxt", "sojs": "nuxt", "so": ("Webframe", "Nuxt.js"),
         "heap_kb": 74, "heap_comp": 1.7, "rel": 12, "iss": 0.87, "vuln": 0, "caps": {"ssr", "typescript", "alta_disponibilidad"}, "sys": {"e-commerce", "blog", "saas", "marketplace", "educativo"}},
        {"nombre": "Angular", "eco": "angular", "lang": "TypeScript", "bojs": "angular", "sojs": "angular", "so": ("Webframe", "Angular"),
         "heap_kb": 135, "heap_comp": 2.6, "rel": 6, "iss": 0.85, "vuln": 1, "caps": {"ssr", "typescript", "multitenant", "alta_disponibilidad"}, "sys": {"erp", "crm", "fintech", "saas", "dashboard", "tickets"}},
        {"nombre": "Svelte / SvelteKit", "eco": "svelte", "lang": "TypeScript/JS", "bojs": "svelte", "sojs": "svelte", "so": ("Webframe", "Svelte"),
         "heap_kb": 18, "heap_comp": 0.7, "rel": 12, "iss": 0.88, "vuln": 0, "caps": {"ssr", "typescript", "soporte_offline"}, "sys": {"blog", "productividad", "dashboard", "e-commerce", "saas"}},
        {"nombre": "Astro", "eco": "astro", "lang": "TypeScript/JS", "bojs": "astro", "sojs": "astro", "so": ("Webframe", "Astro"),
         "heap_kb": 12, "heap_comp": 0.4, "rel": 16, "iss": 0.91, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"blog", "educativo"}},
        {"nombre": "SolidJS", "eco": "solid", "lang": "TypeScript/JS", "bojs": "solid", "sojs": "solid", "so": None,
         "heap_kb": 16, "heap_comp": 0.6, "rel": 9, "iss": 0.87, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"dashboard", "productividad", "red_social"}},
        {"nombre": "Remix", "eco": "react", "lang": "TypeScript/JS", "bojs": "remix", "sojs": "remix", "so": None,
         "heap_kb": 68, "heap_comp": 1.7, "rel": 10, "iss": 0.86, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"e-commerce", "saas", "marketplace"}},
        {"nombre": "Qwik", "eco": "qwik", "lang": "TypeScript", "bojs": "qwik", "sojs": "qwik", "so": None,
         "heap_kb": 14, "heap_comp": 0.5, "rel": 8, "iss": 0.82, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"e-commerce", "blog"}},
        {"nombre": "Alpine.js", "eco": "alpine", "lang": "JavaScript", "bojs": "alpine.js", "sojs": "alpinejs", "so": None,
         "heap_kb": 15, "heap_comp": 0.5, "rel": 5, "iss": 0.84, "vuln": 0, "caps": {"soporte_offline"}, "sys": {"blog", "tickets", "educativo"}},
        {"nombre": "Lit", "eco": "lit", "lang": "TypeScript/JS", "bojs": "lit", "sojs": "litelement", "so": None,
         "heap_kb": 19, "heap_comp": 0.7, "rel": 6, "iss": 0.86, "vuln": 0, "caps": {"typescript", "soporte_offline"}, "sys": {"productividad", "dashboard"}},
    ],

    # 1: Gestión de Estado (1..12)
    1: [
        {"nombre": "Zustand", "eco": "react", "lang": "TypeScript/JS", "bojs": "zustand", "sojs": None, "so": ("Webframe", "React"),
         "heap_kb": 4, "heap_comp": 0.2, "rel": 9, "iss": 0.91, "vuln": 0, "caps": {"typescript", "soporte_offline"}, "sys": {"e-commerce", "saas", "dashboard", "productividad", "red_social"}},
        {"nombre": "Redux Toolkit", "eco": "react", "lang": "TypeScript/JS", "bojs": "redux", "sojs": None, "so": ("Webframe", "React"),
         "heap_kb": 36, "heap_comp": 0.9, "rel": 7, "iss": 0.89, "vuln": 0, "caps": {"typescript", "soporte_offline"}, "sys": {"erp", "fintech", "saas", "crm", "e-commerce", "dashboard"}},
        {"nombre": "Pinia", "eco": "vue", "lang": "TypeScript/JS", "bojs": "pinia", "sojs": None, "so": ("Webframe", "Vue.js"),
         "heap_kb": 6, "heap_comp": 0.2, "rel": 10, "iss": 0.92, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"e-commerce", "saas", "crm", "educativo", "productividad"}},
        {"nombre": "NgRx", "eco": "angular", "lang": "TypeScript", "bojs": "ngrx", "sojs": None, "so": ("Webframe", "Angular"),
         "heap_kb": 45, "heap_comp": 1.1, "rel": 6, "iss": 0.87, "vuln": 0, "caps": {"typescript"}, "sys": {"erp", "fintech", "crm", "saas"}},
        {"nombre": "Jotai", "eco": "react", "lang": "TypeScript/JS", "bojs": "jotai", "sojs": None, "so": None,
         "heap_kb": 5, "heap_comp": 0.2, "rel": 11, "iss": 0.90, "vuln": 0, "caps": {"typescript"}, "sys": {"productividad", "dashboard", "saas"}},
        {"nombre": "MobX", "eco": "react", "lang": "TypeScript/JS", "bojs": "mobx", "sojs": None, "so": None,
         "heap_kb": 28, "heap_comp": 0.7, "rel": 5, "iss": 0.83, "vuln": 0, "caps": {"typescript"}, "sys": {"crm", "dashboard", "erp"}},
        {"nombre": "XState", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "xstate", "sojs": None, "so": None,
         "heap_kb": 32, "heap_comp": 0.8, "rel": 8, "iss": 0.86, "vuln": 0, "caps": {"typescript", "soporte_offline"}, "sys": {"fintech", "erp", "e-commerce", "tickets"}},
        {"nombre": "TanStack Store / Signals", "eco": "agnostic_fe", "lang": "TypeScript", "bojs": "tanstack start", "sojs": None, "so": None,
         "heap_kb": 5, "heap_comp": 0.2, "rel": 14, "iss": 0.90, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"saas", "dashboard", "productividad", "blog"}},
        {"nombre": "Valtio", "eco": "react", "lang": "TypeScript/JS", "bojs": "valtio", "sojs": None, "so": None,
         "heap_kb": 6, "heap_comp": 0.2, "rel": 7, "iss": 0.87, "vuln": 0, "caps": {"typescript"}, "sys": {"productividad", "red_social"}},
        {"nombre": "Vuex (Legacy)", "eco": "vue", "lang": "JavaScript", "bojs": "vuex", "sojs": None, "so": None,
         "heap_kb": 18, "heap_comp": 0.5, "rel": 1, "iss": 0.72, "vuln": 1, "caps": set(), "sys": {"tickets"}},
        {"nombre": "Effector", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "effector", "sojs": None, "so": None,
         "heap_kb": 14, "heap_comp": 0.4, "rel": 7, "iss": 0.85, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"fintech", "saas"}},
        {"nombre": "Estado Nativo (Context / Runes / Signals)", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": None, "sojs": None, "so": ("Language", "TypeScript"),
         "heap_kb": 1, "heap_comp": 0.05, "rel": 12, "iss": 0.93, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"blog", "educativo", "tickets", "productividad"}},
    ],

    # 2: Librería UI (1..14)
    2: [
        {"nombre": "Tailwind CSS", "eco": "agnostic_fe", "lang": "CSS/JS", "bojs": "tailwind css", "sojs": None, "so": ("Language", "HTML/CSS"),
         "heap_kb": 12, "heap_comp": 0.2, "rel": 12, "iss": 0.94, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"e-commerce", "saas", "blog", "marketplace", "red_social", "productividad", "educativo"}},
        {"nombre": "shadcn/ui + Radix", "eco": "react", "lang": "TypeScript", "bojs": "shadcn/ui", "sojs": None, "so": ("Webframe", "React"),
         "heap_kb": 22, "heap_comp": 0.6, "rel": 14, "iss": 0.91, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"saas", "dashboard", "e-commerce", "crm", "productividad", "fintech"}},
        {"nombre": "Material UI (MUI)", "eco": "react", "lang": "TypeScript/JS", "bojs": "material ui", "sojs": None, "so": ("Webframe", "React"),
         "heap_kb": 95, "heap_comp": 2.2, "rel": 12, "iss": 0.86, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"erp", "crm", "dashboard", "tickets", "saas", "educativo"}},
        {"nombre": "Ant Design", "eco": "react", "lang": "TypeScript", "bojs": "ant design", "sojs": None, "so": None,
         "heap_kb": 120, "heap_comp": 2.6, "rel": 14, "iss": 0.87, "vuln": 0, "caps": {"typescript"}, "sys": {"erp", "crm", "dashboard", "fintech", "tickets"}},
        {"nombre": "Chakra UI", "eco": "react", "lang": "TypeScript", "bojs": "chakra ui", "sojs": None, "so": None,
         "heap_kb": 58, "heap_comp": 1.4, "rel": 9, "iss": 0.86, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"saas", "productividad", "educativo", "e-commerce"}},
        {"nombre": "Mantine", "eco": "react", "lang": "TypeScript", "bojs": "mantine", "sojs": None, "so": None,
         "heap_kb": 64, "heap_comp": 1.5, "rel": 12, "iss": 0.92, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"dashboard", "saas", "crm", "productividad"}},
        {"nombre": "Radix UI", "eco": "react", "lang": "TypeScript", "bojs": "radix primitives", "sojs": None, "so": None,
         "heap_kb": 26, "heap_comp": 0.7, "rel": 8, "iss": 0.88, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"saas", "e-commerce", "red_social"}},
        {"nombre": "DaisyUI", "eco": "agnostic_fe", "lang": "CSS", "bojs": "daisyui", "sojs": None, "so": None,
         "heap_kb": 14, "heap_comp": 0.25, "rel": 12, "iss": 0.92, "vuln": 0, "caps": {"ssr"}, "sys": {"blog", "educativo", "productividad", "e-commerce", "tickets"}},
        {"nombre": "Bootstrap", "eco": "agnostic_fe", "lang": "CSS/JS", "bojs": "bootstrap", "sojs": None, "so": ("Language", "HTML/CSS"),
         "heap_kb": 48, "heap_comp": 0.8, "rel": 4, "iss": 0.88, "vuln": 1, "caps": {"ssr"}, "sys": {"educativo", "tickets", "crm", "blog"}},
        {"nombre": "Vuetify", "eco": "vue", "lang": "TypeScript/JS", "bojs": "vuetify", "sojs": None, "so": ("Webframe", "Vue.js"),
         "heap_kb": 86, "heap_comp": 1.9, "rel": 12, "iss": 0.85, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"erp", "crm", "dashboard", "tickets"}},
        {"nombre": "PrimeVue", "eco": "vue", "lang": "TypeScript/JS", "bojs": "primevue", "sojs": None, "so": ("Webframe", "Vue.js"),
         "heap_kb": 72, "heap_comp": 1.6, "rel": 14, "iss": 0.89, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"erp", "crm", "dashboard", "fintech"}},
        {"nombre": "Quasar UI", "eco": "vue", "lang": "TypeScript/JS", "bojs": "quasar", "sojs": "quasar", "so": None,
         "heap_kb": 76, "heap_comp": 1.6, "rel": 10, "iss": 0.88, "vuln": 0, "caps": {"typescript", "ssr", "soporte_offline"}, "sys": {"movil", "erp", "productividad"}},
        {"nombre": "Angular Material", "eco": "angular", "lang": "TypeScript", "bojs": "material angular", "sojs": None, "so": ("Webframe", "Angular"),
         "heap_kb": 88, "heap_comp": 1.9, "rel": 6, "iss": 0.86, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"erp", "crm", "fintech", "tickets"}},
        {"nombre": "Bulma", "eco": "agnostic_fe", "lang": "CSS", "bojs": "bulma", "sojs": None, "so": None,
         "heap_kb": 24, "heap_comp": 0.3, "rel": 3, "iss": 0.79, "vuln": 0, "caps": {"ssr"}, "sys": {"blog", "educativo"}},
    ],

    # 3: Routing (1..6)
    3: [
        {"nombre": "React Router", "eco": "react", "lang": "TypeScript/JS", "bojs": "react router", "sojs": None, "so": ("Webframe", "React"),
         "heap_kb": 20, "heap_comp": 0.4, "rel": 10, "iss": 0.88, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"e-commerce", "saas", "dashboard", "red_social", "crm"}},
        {"nombre": "File-System SSR Router (Next / Nuxt / Astro)", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "next.js", "sojs": "nextjs", "so": ("Webframe", "Next.js"),
         "heap_kb": 10, "heap_comp": 0.25, "rel": 14, "iss": 0.90, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"e-commerce", "blog", "saas", "marketplace", "educativo"}},
        {"nombre": "Vue Router", "eco": "vue", "lang": "TypeScript/JS", "bojs": "vue-router", "sojs": None, "so": ("Webframe", "Vue.js"),
         "heap_kb": 14, "heap_comp": 0.3, "rel": 7, "iss": 0.90, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"e-commerce", "crm", "productividad", "educativo"}},
        {"nombre": "Angular Router", "eco": "angular", "lang": "TypeScript", "bojs": "angular", "sojs": "angular", "so": ("Webframe", "Angular"),
         "heap_kb": 26, "heap_comp": 0.5, "rel": 6, "iss": 0.86, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"erp", "crm", "fintech", "saas"}},
        {"nombre": "TanStack Router", "eco": "react", "lang": "TypeScript", "bojs": "tanstack start", "sojs": None, "so": None,
         "heap_kb": 16, "heap_comp": 0.35, "rel": 16, "iss": 0.91, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"saas", "dashboard", "fintech", "productividad"}},
        {"nombre": "SvelteKit / Nativo SPA Router", "eco": "svelte", "lang": "TypeScript/JS", "bojs": "svelte", "sojs": "sveltekit", "so": ("Webframe", "Svelte"),
         "heap_kb": 6, "heap_comp": 0.15, "rel": 12, "iss": 0.89, "vuln": 0, "caps": {"ssr", "typescript"}, "sys": {"blog", "productividad", "dashboard"}},
    ],

    # 4: Data Fetching (1..8)
    4: [
        {"nombre": "TanStack Query", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "tanstack query", "sojs": None, "so": ("Webframe", "React"),
         "heap_kb": 16, "heap_comp": 0.4, "rel": 14, "iss": 0.92, "vuln": 0, "caps": {"typescript", "soporte_offline", "ssr"}, "sys": {"saas", "e-commerce", "dashboard", "crm", "fintech", "marketplace"}},
        {"nombre": "Axios", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "axios", "sojs": None, "so": ("Language", "JavaScript"),
         "heap_kb": 14, "heap_comp": 0.2, "rel": 8, "iss": 0.86, "vuln": 1, "caps": {"typescript"}, "sys": {"e-commerce", "erp", "crm", "tickets", "educativo"}},
        {"nombre": "SWR", "eco": "react", "lang": "TypeScript/JS", "bojs": "swr", "sojs": None, "so": ("Webframe", "Next.js"),
         "heap_kb": 8, "heap_comp": 0.25, "rel": 8, "iss": 0.88, "vuln": 0, "caps": {"typescript", "ssr", "soporte_offline"}, "sys": {"e-commerce", "blog", "saas", "red_social"}},
        {"nombre": "Apollo Client (GraphQL)", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "apollo client", "sojs": None, "so": None,
         "heap_kb": 46, "heap_comp": 1.1, "rel": 10, "iss": 0.85, "vuln": 0, "caps": {"graphql", "typescript", "soporte_offline", "ssr"}, "sys": {"marketplace", "red_social", "saas", "e-commerce"}},
        {"nombre": "tRPC", "eco": "node_ts_rpc", "lang": "TypeScript", "bojs": "trpc", "sojs": "trpc", "so": ("Language", "TypeScript"),
         "heap_kb": 10, "heap_comp": 0.3, "rel": 11, "iss": 0.90, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"saas", "productividad", "dashboard"}},
        {"nombre": "URQL (GraphQL)", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "urql", "sojs": None, "so": None,
         "heap_kb": 20, "heap_comp": 0.5, "rel": 6, "iss": 0.86, "vuln": 0, "caps": {"graphql", "typescript", "ssr", "soporte_offline"}, "sys": {"e-commerce", "saas", "blog"}},
        {"nombre": "Relay (GraphQL)", "eco": "react", "lang": "TypeScript/JS", "bojs": "relay", "sojs": None, "so": None,
         "heap_kb": 42, "heap_comp": 1.0, "rel": 5, "iss": 0.83, "vuln": 0, "caps": {"graphql", "typescript"}, "sys": {"red_social", "marketplace"}},
        {"nombre": "Fetch API Nativo / Ky", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "ky", "sojs": None, "so": ("Language", "JavaScript"),
         "heap_kb": 3, "heap_comp": 0.08, "rel": 7, "iss": 0.91, "vuln": 0, "caps": {"typescript", "ssr"}, "sys": {"blog", "educativo", "productividad", "tickets"}},
    ],

    # 5: Tecnología Backend (1..12)
    5: [
        {"nombre": "Node.js + Express", "eco": "node", "lang": "TypeScript/JS", "bojs": "express", "sojs": "express", "so": ("Webframe", "Node.js"),
         "ram_mb": 70, "ram_usr": 0.09, "rel": 6, "iss": 0.84, "vuln": 1, "caps": {"tiempo_real", "graphql", "typescript"}, "sys": {"e-commerce", "saas", "red_social", "marketplace", "tickets", "blog"}},
        {"nombre": "NestJS", "eco": "node", "lang": "TypeScript", "bojs": "nest", "sojs": "nest", "so": ("Webframe", "NestJS"),
         "ram_mb": 105, "ram_usr": 0.10, "rel": 12, "iss": 0.90, "vuln": 0, "caps": {"tiempo_real", "graphql", "typescript", "multitenant", "alta_disponibilidad"}, "sys": {"saas", "erp", "e-commerce", "fintech", "marketplace", "crm"}},
        {"nombre": "Fastify (Node.js)", "eco": "node", "lang": "TypeScript/JS", "bojs": "fastify", "sojs": "fastify", "so": ("Webframe", "Fastify"),
         "ram_mb": 55, "ram_usr": 0.07, "rel": 12, "iss": 0.91, "vuln": 0, "caps": {"alta_disponibilidad", "tiempo_real", "typescript", "graphql"}, "sys": {"e-commerce", "saas", "red_social", "fintech", "dashboard"}},
        {"nombre": "FastAPI (Python)", "eco": "python", "lang": "Python", "bojs": None, "sojs": None, "so": ("Webframe", "FastAPI"),
         "ram_mb": 65, "ram_usr": 0.08, "rel": 12, "iss": 0.90, "vuln": 0, "caps": {"alta_disponibilidad", "tiempo_real", "graphql", "multitenant"}, "sys": {"dashboard", "saas", "fintech", "educativo", "productividad", "e-commerce"}},
        {"nombre": "Django (Python)", "eco": "python", "lang": "Python", "bojs": None, "sojs": None, "so": ("Webframe", "Django"),
         "ram_mb": 120, "ram_usr": 0.13, "rel": 8, "iss": 0.92, "vuln": 0, "caps": {"multitenant", "autenticacion_oauth", "ssr"}, "sys": {"erp", "crm", "educativo", "blog", "saas", "e-commerce"}},
        {"nombre": "Flask (Python)", "eco": "python", "lang": "Python", "bojs": None, "sojs": None, "so": ("Webframe", "Flask"),
         "ram_mb": 52, "ram_usr": 0.11, "rel": 5, "iss": 0.88, "vuln": 0, "caps": set(), "sys": {"blog", "tickets", "educativo", "dashboard"}},
        {"nombre": "Spring Boot (Java)", "eco": "java", "lang": "Java/Kotlin", "bojs": None, "sojs": None, "so": ("Webframe", "Spring Boot"),
         "ram_mb": 250, "ram_usr": 0.11, "rel": 10, "iss": 0.93, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant", "autenticacion_oauth", "graphql"}, "sys": {"erp", "fintech", "crm", "e-commerce", "marketplace"}},
        {"nombre": "Go (Gin / Fiber)", "eco": "go", "lang": "Go", "bojs": None, "sojs": None, "so": ("Language", "Go"),
         "ram_mb": 24, "ram_usr": 0.03, "rel": 8, "iss": 0.91, "vuln": 0, "caps": {"alta_disponibilidad", "tiempo_real", "multitenant"}, "sys": {"red_social", "fintech", "e-commerce", "marketplace", "saas", "movil"}},
        {"nombre": "ASP.NET Core (C#)", "eco": "dotnet", "lang": "C#", "bojs": None, "sojs": None, "so": ("Webframe", "ASP.NET Core"),
         "ram_mb": 110, "ram_usr": 0.08, "rel": 10, "iss": 0.93, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant", "tiempo_real", "autenticacion_oauth"}, "sys": {"erp", "fintech", "crm", "saas", "tickets"}},
        {"nombre": "Laravel (PHP)", "eco": "php", "lang": "PHP", "bojs": None, "sojs": None, "so": ("Webframe", "Laravel"),
         "ram_mb": 95, "ram_usr": 0.22, "rel": 12, "iss": 0.90, "vuln": 0, "caps": {"ssr", "multitenant", "autenticacion_oauth"}, "sys": {"e-commerce", "crm", "blog", "educativo", "tickets"}},
        {"nombre": "Ruby on Rails", "eco": "ruby", "lang": "Ruby", "bojs": None, "sojs": None, "so": ("Webframe", "Ruby on Rails"),
         "ram_mb": 160, "ram_usr": 0.28, "rel": 8, "iss": 0.89, "vuln": 0, "caps": {"ssr", "tiempo_real"}, "sys": {"saas", "marketplace", "e-commerce", "productividad"}},
        {"nombre": "Hono (Edge / Node / Bun)", "eco": "node", "lang": "TypeScript", "bojs": "hono", "sojs": "bun", "so": None,
         "ram_mb": 28, "ram_usr": 0.05, "rel": 16, "iss": 0.93, "vuln": 0, "caps": {"alta_disponibilidad", "typescript"}, "sys": {"blog", "saas", "productividad", "movil"}},
    ],

    # 6: ORM / Datos (1..12)
    6: [
        {"nombre": "Prisma", "eco": "node_sql", "lang": "TypeScript/JS", "bojs": "prisma", "sojs": None, "so": ("Language", "TypeScript"),
         "ram_mb": 42, "ram_usr": 0.04, "rel": 16, "iss": 0.88, "vuln": 0, "caps": {"typescript", "multitenant"}, "sys": {"saas", "e-commerce", "marketplace", "crm", "productividad"}},
        {"nombre": "Drizzle ORM", "eco": "node_sql", "lang": "TypeScript", "bojs": "drizzle orm", "sojs": None, "so": ("Language", "TypeScript"),
         "ram_mb": 12, "ram_usr": 0.01, "rel": 16, "iss": 0.90, "vuln": 0, "caps": {"typescript", "multitenant", "alta_disponibilidad"}, "sys": {"saas", "e-commerce", "fintech", "dashboard", "blog"}},
        {"nombre": "TypeORM", "eco": "node_sql", "lang": "TypeScript/JS", "bojs": "typeorm", "sojs": None, "so": None,
         "ram_mb": 34, "ram_usr": 0.03, "rel": 6, "iss": 0.78, "vuln": 1, "caps": {"typescript"}, "sys": {"erp", "crm", "saas"}},
        {"nombre": "Sequelize", "eco": "node_sql", "lang": "JavaScript/TS", "bojs": "sequelize", "sojs": None, "so": None,
         "ram_mb": 30, "ram_usr": 0.03, "rel": 6, "iss": 0.80, "vuln": 1, "caps": set(), "sys": {"tickets", "crm"}},
        {"nombre": "Mongoose (MongoDB ODM)", "eco": "node_mongo", "lang": "TypeScript/JS", "bojs": "mongoose", "sojs": None, "so": ("Database", "MongoDB"),
         "ram_mb": 26, "ram_usr": 0.03, "rel": 12, "iss": 0.88, "vuln": 0, "caps": {"typescript"}, "sys": {"red_social", "blog", "movil", "productividad"}},
        {"nombre": "SQLAlchemy", "eco": "python_sql", "lang": "Python", "bojs": None, "sojs": None, "so": ("Language", "Python"),
         "ram_mb": 28, "ram_usr": 0.02, "rel": 10, "iss": 0.94, "vuln": 0, "caps": {"multitenant", "alta_disponibilidad"}, "sys": {"fintech", "dashboard", "saas", "erp", "educativo"}},
        {"nombre": "Django ORM", "eco": "python_django", "lang": "Python", "bojs": None, "sojs": None, "so": ("Webframe", "Django"),
         "ram_mb": 32, "ram_usr": 0.03, "rel": 8, "iss": 0.92, "vuln": 0, "caps": {"multitenant"}, "sys": {"erp", "crm", "educativo", "blog", "e-commerce"}},
        {"nombre": "Hibernate / Spring Data JPA", "eco": "java_sql", "lang": "Java/Kotlin", "bojs": None, "sojs": None, "so": ("Webframe", "Spring Boot"),
         "ram_mb": 85, "ram_usr": 0.05, "rel": 9, "iss": 0.91, "vuln": 0, "caps": {"multitenant", "alta_disponibilidad"}, "sys": {"erp", "fintech", "crm", "e-commerce"}},
        {"nombre": "Entity Framework Core", "eco": "dotnet_sql", "lang": "C#", "bojs": None, "sojs": None, "so": ("Webframe", "ASP.NET Core"),
         "ram_mb": 45, "ram_usr": 0.03, "rel": 10, "iss": 0.93, "vuln": 0, "caps": {"multitenant", "alta_disponibilidad"}, "sys": {"erp", "fintech", "crm", "saas"}},
        {"nombre": "GORM / sqlc (Go)", "eco": "go_sql", "lang": "Go", "bojs": None, "sojs": None, "so": ("Language", "Go"),
         "ram_mb": 10, "ram_usr": 0.01, "rel": 9, "iss": 0.89, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"red_social", "fintech", "saas", "marketplace"}},
        {"nombre": "Eloquent ORM (Laravel)", "eco": "php_sql", "lang": "PHP", "bojs": None, "sojs": None, "so": ("Webframe", "Laravel"),
         "ram_mb": 24, "ram_usr": 0.03, "rel": 12, "iss": 0.90, "vuln": 0, "caps": {"multitenant"}, "sys": {"e-commerce", "crm", "blog", "educativo"}},
        {"nombre": "ActiveRecord (Rails)", "eco": "ruby_sql", "lang": "Ruby", "bojs": None, "sojs": None, "so": ("Webframe", "Ruby on Rails"),
         "ram_mb": 38, "ram_usr": 0.04, "rel": 8, "iss": 0.89, "vuln": 0, "caps": set(), "sys": {"saas", "marketplace", "e-commerce"}},
    ],

    # 7: Autenticación (1..9)
    7: [
        {"nombre": "JWT + OAuth2 Estándar", "eco": "agnostic_be", "lang": "Multi-lenguaje", "bojs": "jose", "sojs": None, "so": None,
         "ram_mb": 8, "ram_usr": 0.005, "rel": 10, "iss": 0.93, "vuln": 0, "caps": {"autenticacion_oauth", "alta_disponibilidad", "typescript"}, "sys": {"e-commerce", "saas", "movil", "red_social", "fintech"}},
        {"nombre": "Better Auth", "eco": "node", "lang": "TypeScript", "bojs": "better auth", "sojs": None, "so": ("Language", "TypeScript"),
         "ram_mb": 14, "ram_usr": 0.01, "rel": 16, "iss": 0.92, "vuln": 0, "caps": {"autenticacion_oauth", "multitenant", "typescript"}, "sys": {"saas", "e-commerce", "productividad", "marketplace"}},
        {"nombre": "Auth.js (NextAuth)", "eco": "node", "lang": "TypeScript/JS", "bojs": "nextauth.js", "sojs": None, "so": ("Webframe", "Next.js"),
         "ram_mb": 16, "ram_usr": 0.01, "rel": 10, "iss": 0.84, "vuln": 0, "caps": {"autenticacion_oauth", "ssr", "typescript"}, "sys": {"saas", "blog", "e-commerce", "educativo"}},
        {"nombre": "Auth0 (Okta)", "eco": "agnostic_be", "lang": "SaaS / Multi", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 10, "ram_usr": 0.005, "rel": 12, "iss": 0.92, "vuln": 0, "caps": {"autenticacion_oauth", "multitenant", "alta_disponibilidad"}, "sys": {"saas", "fintech", "erp", "marketplace", "e-commerce"}},
        {"nombre": "Keycloak (IAM Open-Source)", "eco": "agnostic_be", "lang": "Java / OIDC", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 220, "ram_usr": 0.05, "rel": 10, "iss": 0.91, "vuln": 0, "caps": {"autenticacion_oauth", "multitenant", "alta_disponibilidad"}, "sys": {"erp", "fintech", "crm", "educativo"}},
        {"nombre": "Clerk", "eco": "agnostic_be", "lang": "TypeScript / Multi", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 8, "ram_usr": 0.005, "rel": 14, "iss": 0.92, "vuln": 0, "caps": {"autenticacion_oauth", "multitenant", "typescript", "ssr"}, "sys": {"saas", "marketplace", "productividad"}},
        {"nombre": "Supabase / Firebase Auth", "eco": "agnostic_be", "lang": "Multi-lenguaje", "bojs": "supabase", "sojs": None, "so": ("Platform", "Supabase"),
         "ram_mb": 8, "ram_usr": 0.005, "rel": 12, "iss": 0.91, "vuln": 0, "caps": {"autenticacion_oauth", "tiempo_real", "alta_disponibilidad"}, "sys": {"movil", "red_social", "saas", "productividad", "e-commerce"}},
        {"nombre": "Passport.js (Legacy Node)", "eco": "node", "lang": "JavaScript", "bojs": "passport", "sojs": None, "so": None,
         "ram_mb": 16, "ram_usr": 0.015, "rel": 2, "iss": 0.74, "vuln": 1, "caps": {"autenticacion_oauth"}, "sys": {"tickets", "blog"}},
        {"nombre": "Seguridad Nativa Framework (Spring/Django/Identity)", "eco": "native_be", "lang": "Nativo Backend", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 18, "ram_usr": 0.01, "rel": 10, "iss": 0.94, "vuln": 0, "caps": {"autenticacion_oauth", "multitenant", "alta_disponibilidad"}, "sys": {"erp", "fintech", "crm", "educativo", "e-commerce"}},
    ],

    # 8: Validación (1..8)
    8: [
        {"nombre": "Zod", "eco": "node", "lang": "TypeScript", "bojs": "zod", "sojs": None, "so": ("Language", "TypeScript"),
         "ram_mb": 8, "ram_usr": 0.005, "rel": 11, "iss": 0.91, "vuln": 0, "caps": {"typescript"}, "sys": {"saas", "e-commerce", "dashboard", "productividad", "marketplace"}},
        {"nombre": "Valibot", "eco": "node", "lang": "TypeScript", "bojs": "valibot", "sojs": None, "so": None,
         "ram_mb": 3, "ram_usr": 0.002, "rel": 14, "iss": 0.93, "vuln": 0, "caps": {"typescript"}, "sys": {"blog", "e-commerce", "saas", "movil"}},
        {"nombre": "Class Validator", "eco": "node", "lang": "TypeScript", "bojs": "validator", "sojs": None, "so": ("Webframe", "NestJS"),
         "ram_mb": 12, "ram_usr": 0.008, "rel": 5, "iss": 0.82, "vuln": 0, "caps": {"typescript"}, "sys": {"erp", "saas", "crm", "fintech"}},
        {"nombre": "Joi", "eco": "node", "lang": "JavaScript/TS", "bojs": "joi", "sojs": None, "so": None,
         "ram_mb": 14, "ram_usr": 0.01, "rel": 6, "iss": 0.86, "vuln": 0, "caps": set(), "sys": {"e-commerce", "tickets"}},
        {"nombre": "Yup", "eco": "node", "lang": "TypeScript/JS", "bojs": "yup", "sojs": None, "so": None,
         "ram_mb": 10, "ram_usr": 0.006, "rel": 5, "iss": 0.83, "vuln": 0, "caps": {"typescript"}, "sys": {"crm", "educativo"}},
        {"nombre": "Pydantic v2 (Python)", "eco": "python", "lang": "Python/Rust", "bojs": None, "sojs": None, "so": ("Webframe", "FastAPI"),
         "ram_mb": 10, "ram_usr": 0.004, "rel": 14, "iss": 0.94, "vuln": 0, "caps": {"alta_disponibilidad"}, "sys": {"fintech", "dashboard", "saas", "educativo", "erp"}},
        {"nombre": "Jakarta Bean Validation / Hibernate Validator", "eco": "java", "lang": "Java/Kotlin", "bojs": None, "sojs": None, "so": ("Webframe", "Spring Boot"),
         "ram_mb": 18, "ram_usr": 0.006, "rel": 8, "iss": 0.92, "vuln": 0, "caps": set(), "sys": {"erp", "fintech", "crm"}},
        {"nombre": "Validador Nativo (Go Validator / FluentValidation / Laravel)", "eco": "native_non_js", "lang": "C#/Go/PHP/Ruby", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 8, "ram_usr": 0.003, "rel": 10, "iss": 0.91, "vuln": 0, "caps": set(), "sys": {"erp", "fintech", "e-commerce", "saas", "crm"}},
    ],

    # 9: Logging y Monitoreo (1..8)
    9: [
        {"nombre": "Pino", "eco": "node", "lang": "TypeScript/JS", "bojs": "pino", "sojs": None, "so": ("Webframe", "Node.js"),
         "ram_mb": 8, "ram_usr": 0.003, "rel": 12, "iss": 0.92, "vuln": 0, "caps": {"alta_disponibilidad", "typescript"}, "sys": {"e-commerce", "saas", "fintech", "red_social"}},
        {"nombre": "Winston", "eco": "node", "lang": "JavaScript/TS", "bojs": "winston", "sojs": None, "so": ("Webframe", "Node.js"),
         "ram_mb": 16, "ram_usr": 0.008, "rel": 6, "iss": 0.85, "vuln": 0, "caps": set(), "sys": {"e-commerce", "crm", "tickets", "saas"}},
        {"nombre": "Morgan", "eco": "node", "lang": "JavaScript", "bojs": "morgan", "sojs": None, "so": None,
         "ram_mb": 6, "ram_usr": 0.003, "rel": 3, "iss": 0.82, "vuln": 0, "caps": set(), "sys": {"blog", "tickets", "educativo"}},
        {"nombre": "Bunyan (Legacy)", "eco": "node", "lang": "JavaScript", "bojs": None, "sojs": None, "so": None, "dias_commit": 740, "growth": -15.0,
         "ram_mb": 14, "ram_usr": 0.008, "rel": 1, "iss": 0.68, "vuln": 1, "caps": set(), "sys": {"tickets"}},
        {"nombre": "Loguru / Structlog (Python)", "eco": "python", "lang": "Python", "bojs": None, "sojs": None, "so": ("Language", "Python"),
         "ram_mb": 10, "ram_usr": 0.004, "rel": 9, "iss": 0.93, "vuln": 0, "caps": set(), "sys": {"dashboard", "saas", "educativo", "fintech", "erp"}},
        {"nombre": "SLF4J + Logback / Log4j2 (JVM)", "eco": "java", "lang": "Java", "bojs": None, "sojs": None, "so": ("Language", "Java"),
         "ram_mb": 24, "ram_usr": 0.008, "rel": 10, "iss": 0.92, "vuln": 1, "caps": {"alta_disponibilidad"}, "sys": {"erp", "fintech", "crm"}},
        {"nombre": "Serilog / Zap / Monolog (Nativo Backend)", "eco": "native_non_js", "lang": "C#/Go/PHP/Ruby", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 9, "ram_usr": 0.003, "rel": 10, "iss": 0.92, "vuln": 0, "caps": {"alta_disponibilidad"}, "sys": {"fintech", "erp", "red_social", "e-commerce"}},
        {"nombre": "OpenTelemetry + Grafana/ELK", "eco": "agnostic_be", "lang": "Estándar CNCF", "bojs": None, "sojs": None, "so": ("Platform", "Prometheus"),
         "ram_mb": 65, "ram_usr": 0.015, "rel": 14, "iss": 0.94, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"fintech", "erp", "saas", "marketplace", "e-commerce", "red_social"}},
    ],

    # 10: Base de Datos (1..14)
    10: [
        {"nombre": "PostgreSQL", "eco": "sql", "lang": "SQL", "bojs": None, "sojs": None, "so": ("Database", "PostgreSQL"),
         "ram_mb": 140, "ram_usr": 0.08, "rel": 10, "iss": 0.96, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"e-commerce", "saas", "erp", "fintech", "crm", "marketplace", "dashboard", "educativo"}},
        {"nombre": "MySQL", "eco": "sql", "lang": "SQL", "bojs": None, "sojs": None, "so": ("Database", "MySQL"),
         "ram_mb": 130, "ram_usr": 0.08, "rel": 8, "iss": 0.91, "vuln": 0, "caps": {"alta_disponibilidad"}, "sys": {"e-commerce", "blog", "crm", "educativo", "tickets"}},
        {"nombre": "MongoDB", "eco": "nosql_doc", "lang": "NoSQL BSON", "bojs": "mongodb", "sojs": None, "so": ("Database", "MongoDB"),
         "ram_mb": 220, "ram_usr": 0.11, "rel": 10, "iss": 0.89, "vuln": 0, "caps": {"alta_disponibilidad", "tiempo_real"}, "sys": {"red_social", "blog", "movil", "marketplace", "productividad"}},
        {"nombre": "Supabase (PostgreSQL + Realtime)", "eco": "sql", "lang": "SQL / BaaS", "bojs": "supabase", "sojs": None, "so": ("Database", "Supabase"),
         "ram_mb": 90, "ram_usr": 0.06, "rel": 16, "iss": 0.92, "vuln": 0, "caps": {"tiempo_real", "autenticacion_oauth", "multitenant", "alta_disponibilidad", "graphql"}, "sys": {"saas", "productividad", "movil", "red_social", "e-commerce"}},
        {"nombre": "SQLite / LibSQL (Turso)", "eco": "sql", "lang": "SQL Embebido", "bojs": "pglite", "sojs": None, "so": ("Database", "SQLite"),
         "ram_mb": 18, "ram_usr": 0.02, "rel": 8, "iss": 0.95, "vuln": 0, "caps": {"soporte_offline"}, "sys": {"blog", "movil", "productividad", "tickets", "educativo"}},
        {"nombre": "MariaDB", "eco": "sql", "lang": "SQL", "bojs": None, "sojs": None, "so": ("Database", "MariaDB"),
         "ram_mb": 125, "ram_usr": 0.08, "rel": 8, "iss": 0.90, "vuln": 0, "caps": {"alta_disponibilidad"}, "sys": {"blog", "crm", "educativo", "e-commerce"}},
        {"nombre": "Microsoft SQL Server", "eco": "sql_ms", "lang": "T-SQL", "bojs": None, "sojs": None, "so": ("Database", "Microsoft SQL Server"),
         "ram_mb": 520, "ram_usr": 0.14, "rel": 8, "iss": 0.92, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"erp", "fintech", "crm"}},
        {"nombre": "Redis Stack (In-Memory)", "eco": "nosql_kv", "lang": "Key-Value", "bojs": None, "sojs": None, "so": ("Database", "Redis"),
         "ram_mb": 180, "ram_usr": 0.18, "rel": 10, "iss": 0.91, "vuln": 0, "caps": {"tiempo_real", "alta_disponibilidad"}, "sys": {"red_social", "dashboard"}},
        {"nombre": "Amazon DynamoDB", "eco": "nosql_doc", "lang": "NoSQL Serverless", "bojs": None, "sojs": None, "so": ("Database", "Dynamodb"),
         "ram_mb": 40, "ram_usr": 0.04, "rel": 12, "iss": 0.92, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"e-commerce", "red_social", "movil", "marketplace"}},
        {"nombre": "Cloud Firestore / Firebase", "eco": "nosql_doc", "lang": "NoSQL Realtime", "bojs": None, "sojs": None, "so": ("Database", "Cloud Firestore"),
         "ram_mb": 35, "ram_usr": 0.04, "rel": 12, "iss": 0.90, "vuln": 0, "caps": {"tiempo_real", "soporte_offline", "alta_disponibilidad"}, "sys": {"movil", "red_social", "productividad"}},
        {"nombre": "CockroachDB", "eco": "sql", "lang": "Distributed SQL", "bojs": None, "sojs": None, "so": ("Database", "Cockroachdb"),
         "ram_mb": 380, "ram_usr": 0.12, "rel": 10, "iss": 0.91, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"fintech", "e-commerce", "saas"}},
        {"nombre": "Elasticsearch", "eco": "search", "lang": "Search / JSON", "bojs": None, "sojs": None, "so": ("Database", "Elasticsearch"),
         "ram_mb": 650, "ram_usr": 0.18, "rel": 10, "iss": 0.89, "vuln": 1, "caps": {"alta_disponibilidad"}, "sys": {"dashboard", "marketplace"}},
        {"nombre": "Apache Cassandra", "eco": "nosql_wide", "lang": "CQL", "bojs": None, "sojs": None, "so": ("Database", "Cassandra"),
         "ram_mb": 780, "ram_usr": 0.15, "rel": 6, "iss": 0.86, "vuln": 0, "caps": {"alta_disponibilidad"}, "sys": {"red_social"}},
        {"nombre": "Neo4j", "eco": "graph", "lang": "Cypher Graph", "bojs": None, "sojs": None, "so": ("Database", "Neo4J"),
         "ram_mb": 460, "ram_usr": 0.14, "rel": 8, "iss": 0.88, "vuln": 0, "caps": {"graphql"}, "sys": {"red_social", "fintech"}},
    ],

    # 11: Plataforma Cloud (1..9)
    11: [
        {"nombre": "Amazon Web Services (AWS)", "eco": "cloud_iaas", "lang": "Cloud IaaS/PaaS", "bojs": None, "sojs": None, "so": ("Platform", "Amazon Web Services (AWS)"),
         "ram_mb": 0, "ram_usr": 0, "rel": 16, "iss": 0.95, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"e-commerce", "erp", "fintech", "saas", "marketplace", "red_social"}},
        {"nombre": "Google Cloud Platform (GCP)", "eco": "cloud_iaas", "lang": "Cloud IaaS/PaaS", "bojs": None, "sojs": None, "so": ("Platform", "Google Cloud"),
         "ram_mb": 0, "ram_usr": 0, "rel": 16, "iss": 0.93, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant"}, "sys": {"dashboard", "saas", "red_social", "movil", "e-commerce"}},
        {"nombre": "Microsoft Azure", "eco": "cloud_azure", "lang": "Cloud Enterprise", "bojs": None, "sojs": None, "so": ("Platform", "Microsoft Azure"),
         "ram_mb": 0, "ram_usr": 0, "rel": 16, "iss": 0.93, "vuln": 0, "caps": {"alta_disponibilidad", "multitenant", "autenticacion_oauth"}, "sys": {"erp", "fintech", "crm", "saas"}},
        {"nombre": "Vercel", "eco": "cloud_edge", "lang": "Edge / Serverless", "bojs": None, "sojs": None, "so": ("Platform", "Vercel"),
         "ram_mb": 0, "ram_usr": 0, "rel": 16, "iss": 0.92, "vuln": 0, "caps": {"ssr", "alta_disponibilidad"}, "sys": {"e-commerce", "saas", "blog", "marketplace", "productividad"}},
        {"nombre": "Cloudflare Workers / Pages", "eco": "cloud_edge", "lang": "Edge Global", "bojs": None, "sojs": None, "so": ("Platform", "Cloudflare"),
         "ram_mb": 0, "ram_usr": 0, "rel": 16, "iss": 0.94, "vuln": 0, "caps": {"alta_disponibilidad", "ssr"}, "sys": {"blog", "e-commerce", "saas", "productividad"}},
        {"nombre": "DigitalOcean", "eco": "cloud_vps", "lang": "VPS / App Platform", "bojs": None, "sojs": None, "so": ("Platform", "Digital Ocean"),
         "ram_mb": 0, "ram_usr": 0, "rel": 12, "iss": 0.91, "vuln": 0, "caps": {"alta_disponibilidad"}, "sys": {"saas", "blog", "crm", "educativo", "tickets", "e-commerce"}},
        {"nombre": "Railway / Render", "eco": "cloud_paas", "lang": "Modern PaaS", "bojs": None, "sojs": None, "so": ("Platform", "Railway"),
         "ram_mb": 0, "ram_usr": 0, "rel": 14, "iss": 0.91, "vuln": 0, "caps": set(), "sys": {"saas", "productividad", "educativo", "tickets", "blog"}},
        {"nombre": "Netlify", "eco": "cloud_edge", "lang": "JAMstack / Edge", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 0, "ram_usr": 0, "rel": 12, "iss": 0.89, "vuln": 0, "caps": {"ssr"}, "sys": {"blog", "educativo"}},
        {"nombre": "Heroku (Legacy PaaS)", "eco": "cloud_paas", "lang": "PaaS", "bojs": None, "sojs": None, "so": ("Platform", "Heroku"),
         "ram_mb": 0, "ram_usr": 0, "rel": 6, "iss": 0.80, "vuln": 0, "caps": set(), "sys": {"tickets"}},
    ],

    # 12: Visualización / Gráficas (Opcional: 0..5)
    12: [
        {"nombre": "No requerida (Sin librería de gráficas)", "eco": "none", "lang": "-", "bojs": None, "sojs": None, "so": None,
         "heap_kb": 0, "heap_comp": 0, "rel": 12, "iss": 1.0, "vuln": 0, "caps": set(), "sys": set()},
        {"nombre": "Apache ECharts", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "echarts", "sojs": None, "so": None,
         "heap_kb": 115, "heap_comp": 1.8, "rel": 10, "iss": 0.89, "vuln": 0, "caps": {"graficas"}, "sys": {"dashboard", "erp", "fintech", "crm"}},
        {"nombre": "Recharts", "eco": "react", "lang": "TypeScript/JS", "bojs": "recharts", "sojs": None, "so": None,
         "heap_kb": 62, "heap_comp": 1.2, "rel": 11, "iss": 0.88, "vuln": 0, "caps": {"graficas", "typescript"}, "sys": {"dashboard", "saas", "crm", "fintech"}},
        {"nombre": "Chart.js", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "chart.js", "sojs": None, "so": None,
         "heap_kb": 46, "heap_comp": 0.8, "rel": 7, "iss": 0.89, "vuln": 0, "caps": {"graficas"}, "sys": {"dashboard", "crm", "educativo", "e-commerce"}},
        {"nombre": "D3.js", "eco": "agnostic_fe", "lang": "JavaScript", "bojs": "d3", "sojs": None, "so": None,
         "heap_kb": 78, "heap_comp": 1.4, "rel": 6, "iss": 0.91, "vuln": 0, "caps": {"graficas"}, "sys": {"dashboard", "fintech"}},
    ],

    # 13: Tiempo Real / WebSockets (Opcional: 0..4)
    13: [
        {"nombre": "No requerida (HTTP Estándar)", "eco": "none", "lang": "-", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 0, "ram_usr": 0, "heap_kb": 0, "rel": 12, "iss": 1.0, "vuln": 0, "caps": set(), "sys": set()},
        {"nombre": "Socket.IO", "eco": "node", "lang": "TypeScript/JS", "bojs": "socket.io", "sojs": None, "so": None,
         "ram_mb": 28, "ram_usr": 0.04, "heap_kb": 24, "rel": 9, "iss": 0.89, "vuln": 0, "caps": {"tiempo_real"}, "sys": {"red_social", "tickets", "productividad", "marketplace"}},
        {"nombre": "WebSockets Nativo (ws / FastAPI WS / Gorilla / SignalR)", "eco": "agnostic_be", "lang": "Nativo", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 12, "ram_usr": 0.02, "heap_kb": 4, "rel": 10, "iss": 0.92, "vuln": 0, "caps": {"tiempo_real", "alta_disponibilidad"}, "sys": {"red_social", "dashboard", "fintech", "tickets", "movil"}},
        {"nombre": "Pusher / Ably / Supabase Realtime", "eco": "agnostic_be", "lang": "Cloud Realtime", "bojs": None, "sojs": None, "so": ("Platform", "Supabase"),
         "ram_mb": 6, "ram_usr": 0.005, "heap_kb": 14, "rel": 12, "iss": 0.91, "vuln": 0, "caps": {"tiempo_real", "alta_disponibilidad"}, "sys": {"saas", "productividad", "movil", "red_social"}},
    ],

    # 14: Cola de Mensajes / Async (Opcional: 0..4)
    14: [
        {"nombre": "No requerida (Procesamiento Síncrono)", "eco": "none", "lang": "-", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 0, "ram_usr": 0, "rel": 12, "iss": 1.0, "vuln": 0, "caps": set(), "sys": set()},
        {"nombre": "BullMQ + Redis", "eco": "node", "lang": "TypeScript/JS", "bojs": "bullmq", "sojs": None, "so": ("Database", "Redis"),
         "ram_mb": 65, "ram_usr": 0.02, "rel": 14, "iss": 0.92, "vuln": 0, "caps": {"alta_disponibilidad", "cola_mensajes"}, "sys": {"e-commerce", "saas", "marketplace"}},
        {"nombre": "RabbitMQ / Celery", "eco": "agnostic_be", "lang": "AMQP / Multi", "bojs": None, "sojs": None, "so": ("Platform", "Docker"),
         "ram_mb": 145, "ram_usr": 0.03, "rel": 10, "iss": 0.91, "vuln": 0, "caps": {"alta_disponibilidad", "cola_mensajes"}, "sys": {"erp", "e-commerce", "fintech", "saas"}},
        {"nombre": "Apache Kafka", "eco": "agnostic_be", "lang": "Event Streaming", "bojs": None, "sojs": None, "so": ("Platform", "Kubernetes"),
         "ram_mb": 520, "ram_usr": 0.05, "rel": 10, "iss": 0.92, "vuln": 0, "caps": {"alta_disponibilidad", "cola_mensajes", "tiempo_real"}, "sys": {"fintech", "red_social", "marketplace"}},
    ],

    # 15: Testing y QA (Opcional: 0..5) -> alimentado por data/testing.json!
    15: [
        {"nombre": "No requerida (Sin suite automatizada)", "eco": "none", "lang": "-", "bojs": None, "sojs": None, "so": None,
         "ram_mb": 0, "heap_kb": 0, "rel": 12, "iss": 1.0, "vuln": 0, "caps": set(), "sys": set()},
        {"nombre": "Vitest + Playwright", "eco": "agnostic_fe", "lang": "TypeScript/JS", "bojs": "vitest", "sojs": "vitest", "so": ("Platform", "Vite"),
         "ram_mb": 0, "heap_kb": 0, "rel": 16, "iss": 0.95, "vuln": 0, "caps": {"testing_qa", "typescript"}, "sys": {"saas", "e-commerce", "fintech", "dashboard", "marketplace", "erp"}},
        {"nombre": "Jest + Cypress", "eco": "agnostic_fe", "lang": "JavaScript/TS", "bojs": "jest", "sojs": "jest", "so": None,
         "ram_mb": 0, "heap_kb": 0, "rel": 8, "iss": 0.85, "vuln": 0, "caps": {"testing_qa"}, "sys": {"e-commerce", "crm", "saas"}},
        {"nombre": "Pytest + Playwright", "eco": "python", "lang": "Python", "bojs": None, "sojs": "playwright", "so": ("Language", "Python"),
         "ram_mb": 0, "heap_kb": 0, "rel": 12, "iss": 0.94, "vuln": 0, "caps": {"testing_qa"}, "sys": {"fintech", "dashboard", "saas", "erp", "educativo"}},
        {"nombre": "JUnit 5 / xUnit / Go Test + Testcontainers", "eco": "native_non_js", "lang": "Java/C#/Go", "bojs": None, "sojs": None, "so": ("Platform", "Docker"),
         "ram_mb": 0, "heap_kb": 0, "rel": 12, "iss": 0.94, "vuln": 0, "caps": {"testing_qa", "alta_disponibilidad"}, "sys": {"erp", "fintech", "crm", "e-commerce"}},
    ],
}


_DEVICON = "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons"
_SIMPLE = "https://cdn.simpleicons.org"

# Mapeo curado de logotipos oficiales SVG y colores de marca para las tecnologías del catálogo
_LOGOS_TECNOLOGIAS: Dict[str, Tuple[str, str]] = {
    # Frontend Frameworks
    "React": (f"{_DEVICON}/react/react-original.svg", "#61DAFB"),
    "Next.js": (f"{_SIMPLE}/nextdotjs/FFFFFF", "#F8FAFC"),
    "Vue.js": (f"{_DEVICON}/vuejs/vuejs-original.svg", "#4FC08D"),
    "Nuxt": (f"{_DEVICON}/nuxtjs/nuxtjs-original.svg", "#00DC82"),
    "Angular": (f"{_DEVICON}/angular/angular-original.svg", "#DD0031"),
    "Svelte / SvelteKit": (f"{_DEVICON}/svelte/svelte-original.svg", "#FF3E00"),
    "Astro": (f"{_SIMPLE}/astro/FF5D01", "#FF5D01"),
    "SolidJS": (f"{_DEVICON}/solidjs/solidjs-original.svg", "#4F88C6"),
    "Remix": (f"{_SIMPLE}/remix/FFFFFF", "#E2E8F0"),
    "Qwik": (f"{_SIMPLE}/qwik/AC7EF4", "#AC7EF4"),
    "Alpine.js": (f"{_DEVICON}/alpinejs/alpinejs-original.svg", "#77C1D2"),
    "Lit": (f"{_SIMPLE}/lit/324FFF", "#324FFF"),
    # State Management
    "Zustand": (f"{_SIMPLE}/react/F59E0B", "#F59E0B"),
    "Redux Toolkit": (f"{_DEVICON}/redux/redux-original.svg", "#764ABC"),
    "Pinia": (f"{_SIMPLE}/pinia/FFD859", "#FFD859"),
    "NgRx": (f"{_DEVICON}/ngrx/ngrx-original.svg", "#BA2BD2"),
    "Jotai": (f"{_SIMPLE}/jotai/FFFFFF", "#E2E8F0"),
    "MobX": (f"{_DEVICON}/mobx/mobx-original.svg", "#FF9955"),
    "XState": (f"{_SIMPLE}/xstate/2C3E50", "#38BDF8"),
    "TanStack Store / Signals": (f"{_SIMPLE}/typescript/38BDF8", "#38BDF8"),
    "Valtio": (f"{_SIMPLE}/react/A855F7", "#A855F7"),
    "Vuex (Legacy)": (f"{_DEVICON}/vuejs/vuejs-original.svg", "#41B883"),
    "Effector": (f"{_SIMPLE}/effector/FF8C00", "#FF8C00"),
    "Estado Nativo (Context / Runes / Signals)": (f"{_DEVICON}/javascript/javascript-original.svg", "#F7DF1E"),
    # UI Libraries
    "Tailwind CSS": (f"{_DEVICON}/tailwindcss/tailwindcss-original.svg", "#38BDF8"),
    "shadcn/ui + Radix": (f"{_SIMPLE}/shadcnui/FFFFFF", "#F8FAFC"),
    "Material UI (MUI)": (f"{_DEVICON}/materialui/materialui-original.svg", "#007FFF"),
    "Ant Design": (f"{_DEVICON}/antdesign/antdesign-original.svg", "#1677FF"),
    "Chakra UI": (f"{_SIMPLE}/chakraui/319795", "#319795"),
    "Mantine": (f"{_SIMPLE}/mantine/339AF0", "#339AF0"),
    "Radix UI": (f"{_SIMPLE}/radixui/FFFFFF", "#E2E8F0"),
    "DaisyUI": (f"{_SIMPLE}/daisyui/1AD1A5", "#1AD1A5"),
    "Bootstrap": (f"{_DEVICON}/bootstrap/bootstrap-original.svg", "#7952B3"),
    "Vuetify": (f"{_DEVICON}/vuetify/vuetify-original.svg", "#1867C0"),
    "PrimeVue": (f"{_SIMPLE}/primevue/41B883", "#41B883"),
    "Quasar UI": (f"{_DEVICON}/quasar/quasar-original.svg", "#1976D2"),
    "Angular Material": (f"{_DEVICON}/angularmaterial/angularmaterial-original.svg", "#DD0031"),
    "Bulma": (f"{_DEVICON}/bulma/bulma-plain.svg", "#00D1B2"),
    # Routing
    "React Router": (f"{_DEVICON}/reactrouter/reactrouter-original.svg", "#CA4245"),
    "File-System SSR Router (Next / Nuxt / Astro)": (f"{_SIMPLE}/nextdotjs/38BDF8", "#38BDF8"),
    "Vue Router": (f"{_DEVICON}/vuejs/vuejs-original.svg", "#4FC08D"),
    "Angular Router": (f"{_DEVICON}/angular/angular-original.svg", "#DD0031"),
    "TanStack Router": (f"{_SIMPLE}/reactquery/10B981", "#10B981"),
    "SvelteKit / Nativo SPA Router": (f"{_DEVICON}/svelte/svelte-original.svg", "#FF3E00"),
    # Data Fetching
    "TanStack Query": (f"{_SIMPLE}/reactquery/FF4154", "#FF4154"),
    "Axios": (f"{_DEVICON}/axios/axios-plain.svg", "#5A29E4"),
    "SWR": (f"{_SIMPLE}/swr/FFFFFF", "#F8FAFC"),
    "Apollo Client (GraphQL)": (f"{_SIMPLE}/apollographql/311C87", "#8B5CF6"),
    "tRPC": (f"{_DEVICON}/trpc/trpc-original.svg", "#398CCB"),
    "URQL (GraphQL)": (f"{_DEVICON}/graphql/graphql-plain.svg", "#E10098"),
    "Relay (GraphQL)": (f"{_DEVICON}/graphql/graphql-plain.svg", "#F26B00"),
    "Fetch API Nativo / Ky": (f"{_DEVICON}/javascript/javascript-original.svg", "#FACC15"),
    # Backends
    "Node.js + Express": (f"{_DEVICON}/nodejs/nodejs-original.svg", "#5FA04E"),
    "NestJS": (f"{_DEVICON}/nestjs/nestjs-original.svg", "#E0234E"),
    "Fastify (Node.js)": (f"{_SIMPLE}/fastify/FFFFFF", "#F8FAFC"),
    "FastAPI (Python)": (f"{_DEVICON}/fastapi/fastapi-original.svg", "#009688"),
    "Django (Python)": (f"{_SIMPLE}/django/44B78B", "#44B78B"),
    "Flask (Python)": (f"{_SIMPLE}/flask/FFFFFF", "#E2E8F0"),
    "Spring Boot (Java)": (f"{_DEVICON}/spring/spring-original.svg", "#6DB33F"),
    "Go (Gin / Fiber)": (f"{_DEVICON}/go/go-original-wordmark.svg", "#00ADD8"),
    "ASP.NET Core (C#)": (f"{_DEVICON}/dotnetcore/dotnetcore-original.svg", "#512BD4"),
    "Laravel (PHP)": (f"{_DEVICON}/laravel/laravel-original.svg", "#FF2D20"),
    "Ruby on Rails": (f"{_DEVICON}/rails/rails-plain.svg", "#CC0000"),
    "Hono (Edge / Node / Bun)": (f"{_SIMPLE}/hono/E36002", "#E36002"),
    # ORM
    "Prisma": (f"{_SIMPLE}/prisma/38BDF8", "#38BDF8"),
    "Drizzle ORM": (f"{_SIMPLE}/drizzle/C5F74F", "#C5F74F"),
    "TypeORM": (f"{_SIMPLE}/typeorm/FE0803", "#FE0803"),
    "Sequelize": (f"{_DEVICON}/sequelize/sequelize-original.svg", "#52B0E7"),
    "Mongoose (MongoDB ODM)": (f"{_DEVICON}/mongoose/mongoose-original.svg", "#880000"),
    "SQLAlchemy": (f"{_DEVICON}/sqlalchemy/sqlalchemy-original.svg", "#D71F00"),
    "Django ORM": (f"{_SIMPLE}/django/44B78B", "#44B78B"),
    "Hibernate / Spring Data JPA": (f"{_DEVICON}/hibernate/hibernate-original.svg", "#BCAE79"),
    "Entity Framework Core": (f"{_DEVICON}/dotnetcore/dotnetcore-original.svg", "#68217A"),
    "GORM / sqlc (Go)": (f"{_DEVICON}/go/go-original.svg", "#00ADD8"),
    "Eloquent ORM (Laravel)": (f"{_DEVICON}/laravel/laravel-original.svg", "#FF2D20"),
    "ActiveRecord (Rails)": (f"{_DEVICON}/ruby/ruby-original.svg", "#CC342D"),
    # Auth
    "JWT + OAuth2 Estándar": (f"{_SIMPLE}/jsonwebtokens/FB015B", "#FB015B"),
    "Better Auth": (f"{_SIMPLE}/typescript/10B981", "#10B981"),
    "Auth.js (NextAuth)": (f"{_SIMPLE}/auth0/38BDF8", "#38BDF8"),
    "Auth0 (Okta)": (f"{_SIMPLE}/auth0/EB5424", "#EB5424"),
    "Keycloak (IAM Open-Source)": (f"{_SIMPLE}/keycloak/4D4D4D", "#00B8E6"),
    "Clerk": (f"{_SIMPLE}/clerk/6C47FF", "#6C47FF"),
    "Supabase / Firebase Auth": (f"{_DEVICON}/supabase/supabase-original.svg", "#3ECF8E"),
    "Passport.js (Legacy Node)": (f"{_SIMPLE}/passport/34E27A", "#34E27A"),
    "Seguridad Nativa Framework (Spring/Django/Identity)": (f"{_DEVICON}/spring/spring-original.svg", "#10B981"),
    # Validation
    "Zod": (f"{_SIMPLE}/zod/3E67B1", "#3E67B1"),
    "Valibot": (f"{_SIMPLE}/typescript/F59E0B", "#F59E0B"),
    "Class Validator": (f"{_DEVICON}/nestjs/nestjs-original.svg", "#E0234E"),
    "Joi": (f"{_DEVICON}/nodejs/nodejs-original.svg", "#38BDF8"),
    "Yup": (f"{_DEVICON}/javascript/javascript-original.svg", "#A855F7"),
    "Pydantic v2 (Python)": (f"{_SIMPLE}/pydantic/E92063", "#E92063"),
    "Jakarta Bean Validation / Hibernate Validator": (f"{_DEVICON}/java/java-original.svg", "#F89820"),
    "Validador Nativo (Go Validator / FluentValidation / Laravel)": (f"{_DEVICON}/go/go-original.svg", "#00ADD8"),
    # Logging
    "Pino": (f"{_DEVICON}/nodejs/nodejs-original.svg", "#68A063"),
    "Winston": (f"{_DEVICON}/nodejs/nodejs-original.svg", "#94A3B8"),
    "Morgan": (f"{_SIMPLE}/express/FFFFFF", "#CBD5E1"),
    "Bunyan (Legacy)": (f"{_DEVICON}/nodejs/nodejs-original.svg", "#F59E0B"),
    "Loguru / Structlog (Python)": (f"{_DEVICON}/python/python-original.svg", "#3776AB"),
    "SLF4J + Logback / Log4j2 (JVM)": (f"{_DEVICON}/java/java-original.svg", "#ED8B00"),
    "Serilog / Zap / Monolog (Nativo Backend)": (f"{_DEVICON}/dotnetcore/dotnetcore-original.svg", "#6366F1"),
    "OpenTelemetry + Grafana/ELK": (f"{_SIMPLE}/opentelemetry/F5A800", "#F5A800"),
    # Databases
    "PostgreSQL": (f"{_DEVICON}/postgresql/postgresql-original.svg", "#336791"),
    "MySQL": (f"{_DEVICON}/mysql/mysql-original.svg", "#4479A1"),
    "MongoDB": (f"{_DEVICON}/mongodb/mongodb-original.svg", "#47A248"),
    "Supabase (PostgreSQL + Realtime)": (f"{_DEVICON}/supabase/supabase-original.svg", "#3ECF8E"),
    "SQLite / LibSQL (Turso)": (f"{_DEVICON}/sqlite/sqlite-original.svg", "#0F80CC"),
    "MariaDB": (f"{_DEVICON}/mariadb/mariadb-original.svg", "#C0765A"),
    "Microsoft SQL Server": (f"{_DEVICON}/microsoftsqlserver/microsoftsqlserver-original.svg", "#CC2927"),
    "Redis Stack (In-Memory)": (f"{_DEVICON}/redis/redis-original.svg", "#DC382D"),
    "Amazon DynamoDB": (f"{_DEVICON}/dynamodb/dynamodb-original.svg", "#4053D6"),
    "Cloud Firestore / Firebase": (f"{_DEVICON}/firebase/firebase-original.svg", "#FFCA28"),
    "CockroachDB": (f"{_SIMPLE}/cockroachlabs/6933FF", "#6933FF"),
    "Elasticsearch": (f"{_DEVICON}/elasticsearch/elasticsearch-original.svg", "#00BFB3"),
    "Apache Cassandra": (f"{_DEVICON}/cassandra/cassandra-original.svg", "#1287B1"),
    "Neo4j": (f"{_DEVICON}/neo4j/neo4j-original.svg", "#018BFF"),
    # Cloud
    "Amazon Web Services (AWS)": ("/static/aws.svg", "#FF9900"),
    "Google Cloud Platform (GCP)": (f"{_DEVICON}/googlecloud/googlecloud-original.svg", "#4285F4"),
    "Microsoft Azure": (f"{_DEVICON}/azure/azure-original.svg", "#0078D4"),
    "Vercel": (f"{_SIMPLE}/vercel/FFFFFF", "#F8FAFC"),
    "Cloudflare Workers / Pages": (f"{_DEVICON}/cloudflare/cloudflare-original.svg", "#F38020"),
    "DigitalOcean": (f"{_DEVICON}/digitalocean/digitalocean-original.svg", "#0080FF"),
    "Railway / Render": (f"{_SIMPLE}/railway/FFFFFF", "#A855F7"),
    "Netlify": (f"{_DEVICON}/netlify/netlify-original.svg", "#00C7B7"),
    "Heroku (Legacy PaaS)": (f"{_DEVICON}/heroku/heroku-original.svg", "#6762A6"),
    # Optional modules
    "Apache ECharts": (f"{_SIMPLE}/apacheecharts/AA344D", "#AA344D"),
    "Recharts": (f"{_DEVICON}/react/react-original.svg", "#22D3EE"),
    "Chart.js": (f"{_DEVICON}/chartjs/chartjs-original.svg", "#FF6384"),
    "D3.js": (f"{_DEVICON}/d3js/d3js-original.svg", "#F9A03C"),
    "Socket.IO": (f"{_SIMPLE}/socketdotio/FFFFFF", "#F8FAFC"),
    "WebSockets Nativo (ws / FastAPI WS / Gorilla / SignalR)": (f"{_SIMPLE}/fastapi/10B981", "#10B981"),
    "Pusher / Ably / Supabase Realtime": (f"{_SIMPLE}/pusher/300D4F", "#3ECF8E"),
    "BullMQ + Redis": (f"{_DEVICON}/redis/redis-original.svg", "#EF4444"),
    "RabbitMQ / Celery": (f"{_DEVICON}/rabbitmq/rabbitmq-original.svg", "#FF6600"),
    "Apache Kafka": (f"{_SIMPLE}/apachekafka/FFFFFF", "#E2E8F0"),
    "Vitest + Playwright": (f"{_DEVICON}/vitest/vitest-original.svg", "#6E9F18"),
    "Jest + Cypress": (f"{_DEVICON}/jest/jest-plain.svg", "#C21325"),
    "Pytest + Playwright": (f"{_DEVICON}/pytest/pytest-original.svg", "#0A9EDC"),
    "JUnit 5 / xUnit / Go Test + Testcontainers": (f"{_DEVICON}/junit/junit-original.svg", "#25A162"),
}


def _resolver_marca_visual(nombre: str, cat_idx: int) -> Tuple[str, str]:
    if nombre in _LOGOS_TECNOLOGIAS:
        return _LOGOS_TECNOLOGIAS[nombre]
    paleta_capas = ["#FF5E3A", "#A855F7", "#38BDF8", "#F59E0B", "#10B981", "#22C55E"]
    return "", paleta_capas[cat_idx % len(paleta_capas)]


def _clamp(val: float, lo: float = 0.05, hi: float = 0.99) -> float:
    return max(lo, min(hi, val))


def construir_base_conocimientos() -> Tuple[Dict[int, Dict[int, TecnologiaInfo]], Dict]:
    """
    Construye el catálogo completo enriquecido con los datasets reales:
    - Mantenimiento M_lib = (score_commit + score_releases + score_issues) / 3
    - Talento T_lib = 0.5*ratio_uso + 0.3*ratio_demanda + 0.2*ratio_admiracion (escalado)
    - Popularidad, Tendencia y Seguridad respaldados por BestOfJS, StateOfJS y StackOverflow.
    """
    bojs_map, sojs_map, so_stats, dataset_summary = _cargar_datasets_crudos()
    so_items = so_stats.get("items", {})

    # Fecha de referencia dinámica basada en el commit más reciente del dataset (con piso SNAPSHOT_DATE)
    ref_date = SNAPSHOT_DATE
    for row in bojs_map.values():
        lc = (row.get("last_commit") or "").strip()[:10]
        if lc:
            try:
                dt_row = datetime.strptime(lc, "%Y-%m-%d")
                if dt_row > ref_date:
                    ref_date = dt_row
            except ValueError:
                pass

    # Referencia min-max logarítmica para estrellas de BestOfJS (umbral dataset 2k .. 250k)
    min_log_stars = math.log10(1500)
    span_log_stars = math.log10(250_000) - min_log_stars

    catalogo_rico: Dict[int, Dict[int, TecnologiaInfo]] = {}

    for cat_idx, lista_defs in _DEFINICION_CATALOGO.items():
        catalogo_rico[cat_idx] = {}
        es_opcional = CAPAS_INFO[cat_idx]["opcional"]

        for pos, d in enumerate(lista_defs):
            id_gen = pos if es_opcional else (pos + 1)
            nombre = d["nombre"]

            # Opción nula en módulos opcionales
            if es_opcional and id_gen == 0:
                catalogo_rico[cat_idx][0] = TecnologiaInfo(
                    id_gen=0,
                    categoria_idx=cat_idx,
                    categoria=NOMBRES_CATEGORIAS[cat_idx],
                    nombre=nombre,
                    ecosistema="none",
                    lenguaje="-",
                    descripcion="Módulo opcional desactivado para evitar sobreingeniería y ahorrar recursos.",
                    popularidad=0.0,
                    mantenimiento=1.0,
                    talento=1.0,
                    tendencia=0.5,
                    seguridad=1.0,
                    fuente_datos="Regla de Parsimonia",
                )
                continue

            fuentes = []
            stars = 0
            last_commit_str = "2026-03-25"
            dias_commit = int(d.get("dias_commit", 16))
            monthly_growth = float(d.get("growth", 45.0))
            descripcion = f"Tecnología de {NOMBRES_CATEGORIAS[cat_idx]} ({d['lang']})."
            url = ""

            # 1. Cruce con Best of JS
            bojs_key = (d.get("bojs") or "").lower()
            bojs_row = bojs_map.get(bojs_key) if bojs_key else None
            if not bojs_row and bojs_key:
                # Búsqueda flexible por prefijo exacto de palabra
                for k, v in bojs_map.items():
                    if k == bojs_key or k.startswith(bojs_key + " "):
                        bojs_row = v
                        break

            if bojs_row:
                fuentes.append("Best of JS")
                stars = int(float(bojs_row.get("stars") or 0))
                if bojs_row.get("last_commit"):
                    last_commit_str = bojs_row["last_commit"].strip()
                    try:
                        dt = datetime.strptime(last_commit_str[:10], "%Y-%m-%d")
                        dias_commit = max(0, (ref_date - dt).days)
                    except ValueError:
                        dias_commit = 20
                if bojs_row.get("monthly_growth") not in (None, ""):
                    try:
                        monthly_growth = float(bojs_row["monthly_growth"])
                    except ValueError:
                        monthly_growth = 20.0
                if bojs_row.get("description"):
                    descripcion = bojs_row["description"]
                if bojs_row.get("url"):
                    url = bojs_row["url"]

            # 2. Cruce con State of JS / Testing JSON
            sojs_key = (d.get("sojs") or "").lower()
            sojs_entry = sojs_map.get(sojs_key) if sojs_key else None
            sojs_ratios = {}
            if sojs_entry:
                fuentes.append("State of JS 2025")
                sojs_ratios = sojs_entry.get("ratios", {})
                if not url and sojs_entry.get("url"):
                    url = sojs_entry["url"]
                if sojs_entry.get("description"):
                    descripcion = sojs_entry["description"]

            # 3. Cruce con Stack Overflow Survey
            so_ref = d.get("so")
            so_data = None
            if so_ref:
                so_cat, so_name = so_ref
                so_data = so_items.get(so_cat, {}).get(so_name)
                if so_data:
                    fuentes.append("Stack Overflow Survey")

            # --- CÁLCULO FORMAL DE VARIABLES DESDE DATASETS ---

            # A) Mantenimiento Activo (Ecuación de Variables a optimizar.md):
            # score_commit = max(0, 1 - dias_ultimo_commit / 365)
            # score_releases = min(1, frecuencia_releases / 12)
            # score_issues = issues_cerrados / issues_totales
            score_commit = max(0.0, 1.0 - (dias_commit / 365.0))
            score_releases = min(1.0, d.get("rel", 8) / 12.0)
            score_issues = d.get("iss", 0.85)
            mantenimiento = _clamp((score_commit + score_releases + score_issues) / 3.0)

            # B) Oferta de Talento (Ecuación de Variables a optimizar.md):
            # T_lib = 0.5*ratio_uso + 0.3*ratio_demanda + 0.2*ratio_admiracion
            so_usada = 0
            so_quiere = 0
            so_admira = 0
            t_signals = []

            if so_data:
                so_usada = so_data["used"]
                so_quiere = so_data["want"]
                so_admira = so_data["admired"]
                raw_t_so = (0.5 * so_data["ratio_uso"]) + (0.3 * so_data["ratio_demanda"]) + (0.2 * so_data["ratio_admiracion"])
                norm_t_so = min(0.98, math.sqrt(min(1.0, raw_t_so / 0.44)))
                t_signals.append(norm_t_so)
            elif cat_idx in (0, 5, 10, 11):
                # Frameworks principales/BD/Cloud ausentes en SO Survey tienen menor cuota de mercado laboral global
                t_signals.append(0.26)

            if sojs_ratios:
                u_r = float(sojs_ratios.get("usage", 0.2))
                i_r = float(sojs_ratios.get("interest", 0.3))
                ret_r = float(sojs_ratios.get("retention", 0.6))
                raw_t_js = (0.5 * u_r) + (0.3 * i_r) + (0.2 * ret_r)
                t_signals.append(min(0.98, raw_t_js * 1.22))

            if stars > 0:
                star_norm = _clamp((math.log10(max(1500, stars)) - min_log_stars) / span_log_stars, 0.15, 0.98)
                t_signals.append(star_norm)

            talento = _clamp(sum(t_signals) / len(t_signals) if t_signals else 0.65)

            # C) Popularidad (Estrellas GitHub + Adopción en Encuestas)
            pop_signals = []
            if stars > 0:
                pop_signals.append(_clamp((math.log10(max(1500, stars)) - min_log_stars) / span_log_stars, 0.15, 0.98))
            if so_data:
                pop_signals.append(min(0.98, math.sqrt(min(1.0, so_data["ratio_uso"] / 0.50))))
            if sojs_ratios:
                pop_signals.append(min(0.98, 0.6 * float(sojs_ratios.get("usage", 0.25)) + 0.4 * float(sojs_ratios.get("awareness", 0.5))))
            popularidad = _clamp(sum(pop_signals) / len(pop_signals) if pop_signals else 0.70)

            # D) Tendencia (Crecimiento mensual BestOfJS + Interés/Retención StateOfJS + Demanda/Uso SO)
            trend_signals = []
            if bojs_row and bojs_row.get("monthly_growth") not in (None, ""):
                # Crecimiento mensual: <= -50 -> ~0.25, 0 -> ~0.50, +200 -> ~0.85, +600 -> ~0.96
                if monthly_growth >= 0:
                    g_score = 0.52 + 0.45 * min(1.0, math.log10(1 + monthly_growth) / math.log10(800))
                else:
                    g_score = max(0.18, 0.52 - 0.34 * min(1.0, abs(monthly_growth) / 200.0))
                trend_signals.append(g_score)
            if sojs_ratios:
                trend_signals.append(0.55 * float(sojs_ratios.get("retention", 0.65)) + 0.45 * float(sojs_ratios.get("interest", 0.35)))
            if so_data and so_data["used"] > 0:
                momentum = so_data["want"] / max(1, so_data["used"])
                # momentum ~0.4 (declive), ~0.75 (estable-alto), >=1.1 (alto crecimiento como Svelte/Rust/Go/Supabase)
                trend_signals.append(_clamp(0.35 + 0.50 * min(1.3, momentum)))
            tendencia = _clamp(sum(trend_signals) / len(trend_signals) if trend_signals else 0.72)

            # E) Seguridad (Índice de vulnerabilidades conocidas, parches activos y tipado)
            vulns = int(d.get("vuln", 0))
            bonus_ts = 0.04 if "typescript" in d.get("caps", set()) or d["lang"] in ("Rust", "Go", "C#", "Java/Kotlin") else 0.0
            seguridad = _clamp(0.72 + (0.24 * mantenimiento) - (0.14 * vulns) + bonus_ts)

            icono_url, color_marca = _resolver_marca_visual(nombre, cat_idx)

            catalogo_rico[cat_idx][id_gen] = TecnologiaInfo(
                id_gen=id_gen,
                categoria_idx=cat_idx,
                categoria=NOMBRES_CATEGORIAS[cat_idx],
                nombre=nombre,
                ecosistema=d["eco"],
                lenguaje=d["lang"],
                descripcion=descripcion,
                url=url,
                icono_url=icono_url,
                color_marca=color_marca,
                popularidad=popularidad,
                mantenimiento=mantenimiento,
                talento=talento,
                tendencia=tendencia,
                seguridad=seguridad,
                estrellas_github=stars,
                ultimo_commit=last_commit_str,
                dias_ultimo_commit=dias_commit,
                crecimiento_mensual=monthly_growth,
                so_usada=so_usada,
                so_quiere=so_quiere,
                so_admira=so_admira,
                frecuencia_releases=float(d.get("rel", 8)),
                ratio_issues_cerrados=float(d.get("iss", 0.85)),
                vulnerabilidades_conocidas=vulns,
                ram_idle_mb=float(d.get("ram_mb", 0.0)),
                ram_por_usuario_mb=float(d.get("ram_usr", 0.0)),
                heap_idle_kb=float(d.get("heap_kb", 0.0)),
                heap_por_componente_kb=float(d.get("heap_comp", 0.0)),
                capacidades=set(d.get("caps", set())),
                afinidad_sistemas=set(d.get("sys", set())),
                fuente_datos=" + ".join(fuentes) if fuentes else "Catálogo Técnico Curado",
            )

    return catalogo_rico, dataset_summary


# Instancia global cargada al inicio
CATALOGO_RICO, DATASET_SUMMARY = construir_base_conocimientos()

# Diccionario compatible hacia atrás con main.py (listas 1-based para capas core)
CATALOGO_TECNOLOGIAS: Dict[int, List[str]] = {}
for _cat_idx, _items in CATALOGO_RICO.items():
    if CAPAS_INFO[_cat_idx]["opcional"]:
        CATALOGO_TECNOLOGIAS[_cat_idx] = [_items[i].nombre for i in sorted(_items.keys())]
    else:
        CATALOGO_TECNOLOGIAS[_cat_idx] = [""] + [_items[i].nombre for i in sorted(_items.keys())]

LIMITES_GENES_CORE: List[Tuple[int, int]] = [
    (1, max(CATALOGO_RICO[i].keys())) for i in range(12)
]

LIMITES_GENES_COMPLETO: List[Tuple[int, int]] = [
    (0 if CAPAS_INFO[i]["opcional"] else 1, max(CATALOGO_RICO[i].keys()))
    for i in range(len(NOMBRES_CATEGORIAS))
]


def obtener_info_tec(categoria_idx: int, gen_val: int) -> Optional[TecnologiaInfo]:
    return CATALOGO_RICO.get(categoria_idx, {}).get(gen_val)


def obtener_nombre_tec(categoria_idx: int, gen_val: int) -> str:
    info = obtener_info_tec(categoria_idx, gen_val)
    if info:
        return info.nombre
    return f"Tecnología {gen_val}"


# --- MATRIZ Y REGLAS REALES DE COMPATIBILIDAD ENTRE ECOSISTEMAS ---

_SINERGIAS_ESPECIALES: Dict[Tuple[str, str], float] = {
    ("Next.js", "Vercel"): 1.0,
    ("Next.js", "shadcn/ui + Radix"): 1.0,
    ("Next.js", "File-System SSR Router (Next / Nuxt / Astro)"): 1.0,
    ("Next.js", "Auth.js (NextAuth)"): 0.99,
    ("Next.js", "SWR"): 0.98,
    ("Nuxt", "Pinia"): 1.0,
    ("Nuxt", "File-System SSR Router (Next / Nuxt / Astro)"): 1.0,
    ("Nuxt", "Vercel"): 0.96,
    ("Astro", "Tailwind CSS"): 0.99,
    ("Astro", "Cloudflare Workers / Pages"): 0.99,
    ("Astro", "File-System SSR Router (Next / Nuxt / Astro)"): 1.0,
    ("React", "Zustand"): 0.99,
    ("React", "Redux Toolkit"): 0.98,
    ("React", "React Router"): 0.99,
    ("React", "TanStack Query"): 0.99,
    ("React", "shadcn/ui + Radix"): 0.99,
    ("Vue.js", "Pinia"): 1.0,
    ("Vue.js", "Vue Router"): 1.0,
    ("Vue.js", "Vuetify"): 0.98,
    ("Vue.js", "PrimeVue"): 0.98,
    ("Angular", "NgRx"): 1.0,
    ("Angular", "Angular Router"): 1.0,
    ("Angular", "Angular Material"): 1.0,
    ("Svelte / SvelteKit", "SvelteKit / Nativo SPA Router"): 1.0,
    ("Svelte / SvelteKit", "Tailwind CSS"): 0.99,
    ("NestJS", "Class Validator"): 1.0,
    ("NestJS", "Prisma"): 0.98,
    ("NestJS", "TypeORM"): 0.98,
    ("Node.js + Express", "Prisma"): 0.96,
    ("Node.js + Express", "Drizzle ORM"): 0.97,
    ("Fastify (Node.js)", "Pino"): 1.0,
    ("Fastify (Node.js)", "Drizzle ORM"): 0.98,
    ("Hono (Edge / Node / Bun)", "Cloudflare Workers / Pages"): 1.0,
    ("Hono (Edge / Node / Bun)", "Drizzle ORM"): 0.99,
    ("Hono (Edge / Node / Bun)", "Valibot"): 0.99,
    ("FastAPI (Python)", "Pydantic v2 (Python)"): 1.0,
    ("FastAPI (Python)", "SQLAlchemy"): 0.99,
    ("FastAPI (Python)", "Loguru / Structlog (Python)"): 0.98,
    ("FastAPI (Python)", "Pytest + Playwright"): 0.99,
    ("Django (Python)", "Django ORM"): 1.0,
    ("Django (Python)", "Seguridad Nativa Framework (Spring/Django/Identity)"): 0.99,
    ("Django (Python)", "PostgreSQL"): 0.99,
    ("Django (Python)", "RabbitMQ / Celery"): 0.98,
    ("Spring Boot (Java)", "Hibernate / Spring Data JPA"): 1.0,
    ("Spring Boot (Java)", "Jakarta Bean Validation / Hibernate Validator"): 1.0,
    ("Spring Boot (Java)", "SLF4J + Logback / Log4j2 (JVM)"): 1.0,
    ("Spring Boot (Java)", "Seguridad Nativa Framework (Spring/Django/Identity)"): 0.99,
    ("Spring Boot (Java)", "Keycloak (IAM Open-Source)"): 0.97,
    ("ASP.NET Core (C#)", "Entity Framework Core"): 1.0,
    ("ASP.NET Core (C#)", "Microsoft Azure"): 1.0,
    ("ASP.NET Core (C#)", "Microsoft SQL Server"): 0.99,
    ("ASP.NET Core (C#)", "Seguridad Nativa Framework (Spring/Django/Identity)"): 0.99,
    ("Go (Gin / Fiber)", "GORM / sqlc (Go)"): 1.0,
    ("Laravel (PHP)", "Eloquent ORM (Laravel)"): 1.0,
    ("Laravel (PHP)", "MySQL"): 0.98,
    ("Ruby on Rails", "ActiveRecord (Rails)"): 1.0,
    ("Ruby on Rails", "PostgreSQL"): 0.98,
    ("Mongoose (MongoDB ODM)", "MongoDB"): 1.0,
    ("Supabase (PostgreSQL + Realtime)", "Supabase / Firebase Auth"): 1.0,
    ("Cloud Firestore / Firebase", "Supabase / Firebase Auth"): 0.98,
    ("BullMQ + Redis", "Node.js + Express"): 0.98,
    ("BullMQ + Redis", "NestJS"): 0.99,
    ("BullMQ + Redis", "Fastify (Node.js)"): 0.99,
    ("tRPC", "Node.js + Express"): 0.97,
    ("tRPC", "NestJS"): 0.94,
    ("tRPC", "Fastify (Node.js)"): 0.98,
    ("tRPC", "Hono (Edge / Node / Bun)"): 0.97,
    ("tRPC", "Zod"): 1.0,
}

_FRONTEND_ECOS = {"react", "vue", "angular", "svelte", "solid", "astro", "qwik", "alpine", "lit"}
_BACKEND_LANG_ECOS = {"node", "python", "java", "go", "dotnet", "php", "ruby"}


def calcular_compatibilidad_par(a: TecnologiaInfo, b: TecnologiaInfo) -> float:
    """
    Evalúa la compatibilidad real [0.0, 1.0] entre dos tecnologías del stack
    según sus ecosistemas de frontend, lenguaje de ejecución backend, paradigma
    de persistencia (SQL vs NoSQL) y afinidad de despliegue cloud.
    """
    if a.ecosistema == "none" or b.ecosistema == "none":
        return 1.0

    # Sinergia explícita documentada
    par_1 = (a.nombre, b.nombre)
    par_2 = (b.nombre, a.nombre)
    if par_1 in _SINERGIAS_ESPECIALES:
        return _SINERGIAS_ESPECIALES[par_1]
    if par_2 in _SINERGIAS_ESPECIALES:
        return _SINERGIAS_ESPECIALES[par_2]

    # Ordenar por índice de categoría para simplificar reglas asimétricas
    if a.categoria_idx > b.categoria_idx:
        a, b = b, a

    ea, eb = a.ecosistema, b.ecosistema

    # 1. Coherencia dentro de la capa Frontend (categorías 0, 1, 2, 3, 4 y gráficas 12)
    fe_cats = {0, 1, 2, 3, 4, 12}
    if a.categoria_idx in fe_cats and b.categoria_idx in fe_cats:
        # Regla especial para File-System SSR Router y redundancia de routers SPA en meta-frameworks SSR
        if b.nombre.startswith("File-System SSR Router") or a.nombre.startswith("File-System SSR Router"):
            otro = a if b.nombre.startswith("File-System SSR Router") else b
            if otro.categoria_idx == 0:
                return 0.98 if otro.nombre in ("Next.js", "Nuxt", "Astro", "Svelte / SvelteKit", "Remix", "Qwik") else 0.35
            return 0.90

        if a.categoria_idx == 0 and b.categoria_idx == 3:
            if a.nombre in ("Next.js", "Remix") and b.nombre in ("React Router", "TanStack Router"):
                return 0.52  # Meta-framework React ya incluye enrutador SSR integrado
            if a.nombre == "Nuxt" and b.nombre == "Vue Router":
                return 0.65  # Nuxt ya abstrae Vue Router por sistema de archivos

        if ea == "agnostic_fe" or eb == "agnostic_fe":
            return 0.92
        if ea == eb:
            return 0.97
        if ea in _FRONTEND_ECOS and eb in _FRONTEND_ECOS and ea != eb:
            # Ejemplo: React + Pinia, Vue + NgRx, Angular + React Router -> Incompatible!
            return 0.08

    # 2. Regla especial tRPC (requiere Backend TypeScript/Node)
    if a.ecosistema == "node_ts_rpc" or b.ecosistema == "node_ts_rpc":
        otro = b if a.ecosistema == "node_ts_rpc" else a
        if otro.categoria_idx == 5:
            return 0.96 if otro.ecosistema == "node" else 0.12
        if otro.categoria_idx in fe_cats:
            return 0.92

    # 3. Coherencia dentro de la capa Backend (Backend 5 con ORM 6, Auth 7, Validación 8, Logging 9, Colas 14, Testing 15)
    be_cats = {5, 6, 7, 8, 9, 13, 14, 15}
    if a.categoria_idx in be_cats and b.categoria_idx in be_cats:
        if ea in ("agnostic_be", "agnostic_fe") or eb in ("agnostic_be", "agnostic_fe"):
            return 0.90

        # Normalizar prefijo de lenguaje backend (ej. node_sql -> node, python_django -> python)
        base_a = ea.split("_")[0]
        base_b = eb.split("_")[0]

        # Django ORM solo funciona con Django
        if "python_django" in (ea, eb):
            otro = b if ea == "python_django" else a
            if otro.categoria_idx == 5:
                return 1.0 if otro.nombre == "Django (Python)" else 0.10
            return 0.92 if base_a == base_b == "python" else 0.12

        # Seguridad / Validación / Logging nativos para ecosistemas no-JS
        if "native_be" in (ea, eb):
            otro = b if ea == "native_be" else a
            if otro.categoria_idx == 5:
                return 0.96 if otro.nombre in ("Django (Python)", "Spring Boot (Java)", "ASP.NET Core (C#)", "Laravel (PHP)", "Ruby on Rails") else 0.50
            return 0.86

        if "native_non_js" in (ea, eb):
            otro = b if ea == "native_non_js" else a
            otro_base = otro.ecosistema.split("_")[0]
            if otro_base in ("go", "dotnet", "php", "ruby", "java"):
                return 0.94
            if otro_base in ("node", "python"):
                return 0.22
            return 0.85

        if base_a in _BACKEND_LANG_ECOS and base_b in _BACKEND_LANG_ECOS:
            return 0.96 if base_a == base_b else 0.08

    # 4. Coherencia ORM (6) <-> Base de Datos (10)
    if a.categoria_idx == 6 and b.categoria_idx == 10:
        es_orm_mongo = a.ecosistema == "node_mongo"
        es_orm_sql = a.ecosistema.endswith("_sql") or a.ecosistema == "python_django"

        if es_orm_mongo:
            if b.nombre == "MongoDB":
                return 1.0
            if b.ecosistema == "nosql_doc":
                return 0.55
            return 0.05  # Mongoose no sirve con PostgreSQL/MySQL!

        if es_orm_sql:
            if a.nombre == "Entity Framework Core" and b.ecosistema == "sql_ms":
                return 1.0
            if b.ecosistema in ("sql", "sql_ms"):
                # Prisma soporta MongoDB además de SQL
                return 0.96
            if a.nombre == "Prisma" and b.nombre == "MongoDB":
                return 0.86
            return 0.15  # ORM relacional con Redis/Cassandra/Neo4j/Firestore como DB única -> incompatible!

    # 5. Coherencia Frontend / Backend <-> Plataforma Cloud (11)
    if b.categoria_idx == 11:
        if b.ecosistema == "cloud_edge":  # Vercel, Cloudflare, Netlify
            if a.categoria_idx == 0:
                return 0.97 if a.nombre in ("Next.js", "Nuxt", "Astro", "Svelte / SvelteKit", "React", "Vue.js", "Remix", "Qwik") else 0.72
            if a.categoria_idx == 5:
                if a.nombre in ("Hono (Edge / Node / Bun)", "Node.js + Express", "Fastify (Node.js)", "NestJS"):
                    return 0.92
                if a.nombre in ("Spring Boot (Java)", "Django (Python)", "Ruby on Rails", "ASP.NET Core (C#)"):
                    # Plataformas Edge/JAMstack puras requieren backend externo para monolitos pesados
                    return 0.45
        if b.ecosistema == "cloud_azure" and a.ecosistema.startswith("dotnet"):
            return 0.99
        return 0.88

    # 6. Interacción transversal Frontend <-> Backend (HTTP/JSON/GraphQL estándar)
    return 0.88
