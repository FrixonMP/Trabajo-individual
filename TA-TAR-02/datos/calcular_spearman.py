import csv
import math
from pathlib import Path


def average_ranks(values, descending=True):
    indexed = sorted(
        enumerate(values),
        key=lambda x: (-x[1] if descending else x[1], x[0]),
    )
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i
        while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def pearson_corr(x, y):
    n = len(x)
    if n < 2:
        return 0.0
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den_x = math.sqrt(sum((a - mx) ** 2 for a in x))
    den_y = math.sqrt(sum((b - my) ** 2 for b in y))
    return num / (den_x * den_y) if den_x and den_y else 0.0


# Mapeo de categorías MoSCoW
moscow_score = {
    "Must": 4,
    "Should": 3,
    "Could": 2,
    "Won't": 1,
}

# Normalización de etiquetas Kano
kano_categoria_norm = {
    "Básico": "Basico",
    "Basico": "Basico",
    "Rendimiento": "Rendimiento",
    "Atractivo": "Atractivo",
    "Indiferente": "Indiferente",
    "Reverso": "Reverso",
    "Cuestionable": "Cuestionable",
}

base_dir = Path(__file__).resolve().parent

moscow_rows = {}
with open(base_dir / "moscow.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        moscow_rows[row["id"].strip()] = row

votes_rows = []
with open(base_dir / "votacion_ponderada.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        v1 = int(row["V01_Bioquimico"])
        v2 = int(row["V02_Medico"])
        v3 = int(row["V03_Recepcionista"])
        total = int(row["total_puntos"])
        assert v1 + v2 + v3 == total, f"Inconsistencia en total_puntos para {row['id']}"
        votes_rows.append((row["id"].strip(), v1, v2, v3, total))

assert sum(r[1] for r in votes_rows) == 100, "V01_Bioquimico no suma 100 puntos"
assert sum(r[2] for r in votes_rows) == 100, "V02_Medico no suma 100 puntos"
assert sum(r[3] for r in votes_rows) == 100, "V03_Recepcionista no suma 100 puntos"

# Tabulación de respuestas Kano desde kano_respuestas.csv
kano_por_requisito = {}
with open(base_dir / "kano_respuestas.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        req_id = row["requisito_id"].strip()
        raw_cat = row["categoria_item"].strip()
        cat = kano_categoria_norm.get(raw_cat, raw_cat)
        if req_id not in kano_por_requisito:
            kano_por_requisito[req_id] = {
                "Basico": 0,
                "Rendimiento": 0,
                "Atractivo": 0,
                "Indiferente": 0,
                "Reverso": 0,
                "Cuestionable": 0,
            }
        kano_por_requisito[req_id][cat] = kano_por_requisito[req_id].get(cat, 0) + 1

# Cálculo del índice Better = (Atractivo + Rendimiento) / (Atractivo + Rendimiento + Basico + Indiferente)
kano_better_map = {}
for req_id, counts in kano_por_requisito.items():
    a = counts.get("Atractivo", 0)
    o = counts.get("Rendimiento", 0)
    m = counts.get("Basico", 0)
    i = counts.get("Indiferente", 0)
    denom = a + o + m + i
    kano_better_map[req_id] = round((a + o) / denom, 4) if denom > 0 else 0.0

# Correlación de Spearman sobre los 20 requisitos (MoSCoW vs Votación ponderada)
ids_20 = [r[0] for r in votes_rows]
m_vals_20 = [moscow_score[moscow_rows[i]["categoria_moscow"].strip()] for i in ids_20]
v_vals_20 = [r[4] for r in votes_rows]

rho_20 = pearson_corr(
    average_ranks(m_vals_20, descending=True),
    average_ranks(v_vals_20, descending=True),
)

# Correlaciones sobre los 8 requisitos enlazados a Kano
k_ids = list(kano_better_map.keys())
km8 = [moscow_score[moscow_rows[i]["categoria_moscow"].strip()] for i in k_ids]
kk8 = [kano_better_map[i] for i in k_ids]
kv8 = [next(r[4] for r in votes_rows if r[0] == i) for i in k_ids]

rho_mk8 = pearson_corr(average_ranks(km8, True), average_ranks(kk8, True))
rho_mv8 = pearson_corr(average_ranks(km8, True), average_ranks(kv8, True))
rho_kv8 = pearson_corr(average_ranks(kk8, True), average_ranks(kv8, True))

with open(base_dir / "resumen_spearman.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["metrica", "valor"])
    w.writerow(["rho_moscow_voto_20", f"{rho_20:.4f}"])
    w.writerow(["rho_moscow_kano_8", f"{rho_mk8:.4f}"])
    w.writerow(["rho_moscow_voto_8", f"{rho_mv8:.4f}"])
    w.writerow(["rho_kano_voto_8", f"{rho_kv8:.4f}"])

with open(base_dir / "kano_resumen_requisitos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["requisito_id", "Basico", "Rendimiento", "Atractivo", "Indiferente", "indice_better"])
    for req_id in k_ids:
        c = kano_por_requisito[req_id]
        w.writerow([
            req_id,
            c.get("Basico", 0),
            c.get("Rendimiento", 0),
            c.get("Atractivo", 0),
            c.get("Indiferente", 0),
            f"{kano_better_map[req_id]:.2f}",
        ])

print(f"rho_20 (MoSCoW vs Voto): {rho_20:.4f}")
print(f"rho_8  (MoSCoW vs Kano): {rho_mk8:.4f}")
print(f"rho_8  (MoSCoW vs Voto): {rho_mv8:.4f}")
print(f"rho_8  (Kano vs Voto)  : {rho_kv8:.4f}")
