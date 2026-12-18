"""
Script de preprocesamiento de datasets de OptaStek.
Extrae y agrega métricas reales de:
1. Stack Overflow Developer Survey (survey_results_public.csv -> stackoverflow_survey_stats.json)
2. State of JS 2025 (stateofjs.json, stateofjsbe.json, testing.json)
3. Best of JS (bestofjs.csv)
"""
import csv
import io
import json
import os
import subprocess
from collections import Counter

csv.field_size_limit(10_000_000)

DATA_DIR = os.path.dirname(os.path.abspath(__file__))


def aggregate_stackoverflow_survey():
    csv_path = os.path.join(DATA_DIR, "survey_results_public.csv")
    proc = None
    if os.path.exists(csv_path):
        stream = open(csv_path, "r", encoding="utf-8", errors="replace")
    else:
        proc = subprocess.Popen(
            ["git", "cat-file", "blob", "a68b9f79:data/survey_results_public.csv"],
            stdout=subprocess.PIPE,
        )
        stream = io.TextIOWrapper(proc.stdout, encoding="utf-8", errors="replace")

    reader = csv.DictReader(stream)
    categories = [
        ("Language", "LanguageHaveWorkedWith", "LanguageWantToWorkWith", "LanguageAdmired"),
        ("Database", "DatabaseHaveWorkedWith", "DatabaseWantToWorkWith", "DatabaseAdmired"),
        ("Platform", "PlatformHaveWorkedWith", "PlatformWantToWorkWith", "PlatformAdmired"),
        ("Webframe", "WebframeHaveWorkedWith", "WebframeWantToWorkWith", "WebframeAdmired"),
    ]

    totals = Counter()
    used = {cat: Counter() for cat, *_ in categories}
    want = {cat: Counter() for cat, *_ in categories}
    admired = {cat: Counter() for cat, *_ in categories}
    total_rows = 0

    for row in reader:
        total_rows += 1
        for cat, col_u, col_w, col_a in categories:
            u_val = row.get(col_u, "")
            w_val = row.get(col_w, "")
            a_val = row.get(col_a, "")
            has_any = False
            if u_val and u_val != "NA":
                has_any = True
                for item in u_val.split(";"):
                    item = item.strip()
                    if item:
                        used[cat][item] += 1
            if w_val and w_val != "NA":
                has_any = True
                for item in w_val.split(";"):
                    item = item.strip()
                    if item:
                        want[cat][item] += 1
            if a_val and a_val != "NA":
                has_any = True
                for item in a_val.split(";"):
                    item = item.strip()
                    if item:
                        admired[cat][item] += 1
            if has_any:
                totals[cat] += 1

    stream.close()
    if proc:
        proc.wait()

    out = {
        "source": "Stack Overflow Developer Survey",
        "total_rows": total_rows,
        "category_respondents": dict(totals),
        "items": {},
    }
    for cat, *_ in categories:
        out["items"][cat] = {}
        all_names = set(used[cat].keys()) | set(want[cat].keys()) | set(admired[cat].keys())
        tot = max(1, totals[cat])
        for name in sorted(all_names, key=lambda k: used[cat][k], reverse=True):
            u_c = used[cat][name]
            w_c = want[cat][name]
            a_c = admired[cat][name]
            out["items"][cat][name] = {
                "used": u_c,
                "want": w_c,
                "admired": a_c,
                "ratio_uso": round(u_c / tot, 5),
                "ratio_demanda": round(w_c / tot, 5),
                "ratio_admiracion": round(a_c / tot, 5),
            }

    out_path = os.path.join(DATA_DIR, "stackoverflow_survey_stats.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"Guardado {out_path} ({total_rows} encuestados procesados).")


if __name__ == "__main__":
    aggregate_stackoverflow_survey()
