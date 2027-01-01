"""Cotejo empírico de ideas Fase 3 (página web) contra datos FASE_2.

Cada idea del research (FOMC, BanRep, Hawkometer, MacroMicro, monetary.live,
scrollytelling) se probó con un cálculo reproducible sobre los datos del
repo. Los resultados y su interpretación viven en docs/FASE3_COTEJO_IDEAS.md.

Uso::

    python scripts/cotejo_fase3.py

Solo usa la librería estándar. Requiere que existan las tablas y JSON
publicados en ``resultados/`` y ``data/``.
"""

from __future__ import annotations

import csv
import re
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus_bcch_2005_2015.csv"
ANALISIS = ROOT / "resultados" / "analisis_descriptivo"

LABELS = ("hawkish", "dovish", "neutral")
CONNECTORS = re.compile(
    r"\b(pero|sin embargo|no obstante|aunque|si bien|por el contrario|en cambio)\b")


def load(path: Path) -> list[dict[str, str]]:
    """Leer un CSV y devolverlo como lista de filas (diccionarios)."""
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def correlation(pairs: list[tuple[float, float]]) -> float | None:
    """Correlación de Pearson entre pares (x, y); None si hay menos de 10."""
    if len(pairs) < 10:
        return None
    xs = [x for x, _ in pairs]
    ys = [y for _, y in pairs]
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in pairs) / len(pairs)
    sx = statistics.pstdev(xs)
    sy = statistics.pstdev(ys)
    if sx == 0 or sy == 0:
        return None
    return cov / (sx * sy)


def signed_magnitude(action: str, magnitude: str | float | None) -> float | None:
    """Magnitud firmada del acuerdo: subir +, bajar −, mantener 0."""
    if action == "subir" and magnitude is not None:
        return magnitude
    if action == "bajar" and magnitude is not None:
        return -magnitude
    if action == "mantener":
        return 0.0
    return None


def idea_tpm_overlay(acuerdo: list[dict], orientacion: list[dict]) -> None:
    """Idea 2: tono del Acta vs la TPM decidida (132 reuniones)."""
    print("=" * 70)
    print("IDEA 2: TPM overlay — tono vs acuerdo (132 reuniones)")
    print("=" * 70)
    omap = {row["meeting_id"]: row for row in orientacion}
    joined = []
    for row in acuerdo:
        data = omap.get(row["meeting_id"])
        if data is None:
            continue
        try:
            mag = float(row["acuerdo_magnitud_pb_final"])
        except ValueError:
            mag = None
        joined.append((row["meeting_id"], row["fecha"], row["acuerdo_accion"], mag,
                       float(data["tono_neto_general"]), float(data["score_hd_continuo_medio"])))
    for action in ("subir", "bajar", "mantener"):
        tonos = [row[4] for row in joined if row[2] == action]
        if tonos:
            mean = statistics.mean(tonos)
            median = statistics.median(tonos)
            print(f"  {action:8} n={len(tonos):3} tono medio={mean:+.4f} mediana={median:+.4f}")
    signed = [(row[4], signed_magnitude(row[2], row[3])) for row in joined]
    signed = [(x, y) for x, y in signed if y is not None]
    print(f"  corr tono vs magnitud firmada (n={len(signed)}): "
          f"{correlation(signed):.3f}")
    signed2 = [(row[5], signed_magnitude(row[2], row[3])) for row in joined]
    signed2 = [(x, y) for x, y in signed2 if y is not None]
    print(f"  corr score_hd vs magnitud firmada: {correlation(signed2):.3f}")
    ordered = sorted(((row[1], signed_magnitude(row[2], row[3]), row[4])
                      for row in joined if signed_magnitude(row[2], row[3]) is not None),
                     key=lambda item: item[0])
    lag = [(ordered[i][2], ordered[i + 1][1]) for i in range(len(ordered) - 1)]
    print(f"  corr tono_t vs mag_t+1: {correlation(lag):.3f}")


def idea_hawkometer(orientacion: list[dict]) -> None:
    """Idea 1: escala -10/+10 y indicador de giro (3 vs 6 reuniones)."""
    print()
    print("=" * 70)
    print("IDEA 1: Hawkometer -10/+10 + shift (3 vs 6 reuniones)")
    print("=" * 70)
    series = sorted(orientacion, key=lambda row: row["fecha"])
    tonos = [float(row["tono_neto_general"]) for row in series]
    print(f"  tono min={min(tonos):.3f} max={max(tonos):.3f}  "
          f"(*40 -> -8.6..+9.8, encaja en -10/+10)")
    for i in range(6, len(series)):
        current = statistics.mean(float(row["tono_neto_general"]) for row in series[i - 3:i])
        previous = statistics.mean(float(row["tono_neto_general"]) for row in series[i - 6:i - 3])
        shift = current - previous
        if abs(shift) > 0.08:
            print(f"  {series[i]['fecha']} shift={shift:+.3f} "
                  f"cur={current:+.3f} prev={previous:+.3f}")


def idea_heatmap() -> None:
    """Idea 4: heatmap stance × tópico (NMF principal vs etiqueta)."""
    print()
    print("=" * 70)
    print("IDEA 4: stance x topic (NMF principal vs etiqueta)")
    print("=" * 70)
    asig = load(ANALISIS / "asignacion_topicos_modelo_nmf.csv")
    tabla = {row["intervencion_id"]: row for row in load(ANALISIS / "tabla_maestra.csv")}
    topicos = {row["topico_modelo"]: row["nombre_auditado"]
               for row in load(ANALISIS / "topicos_modelo_nmf.csv")}
    empty = {"hawkish": 0, "dovish": 0, "neutral": 0, "total": 0}
    cross: dict[str, dict[str, int]] = defaultdict(lambda: dict(empty))
    for row in asig:
        master = tabla.get(row["intervencion_id"])
        if master is None or master["etiqueta_analisis"] not in LABELS:
            continue
        cont = cross[row["topico_modelo_1"]]
        cont[master["etiqueta_analisis"]] += 1
        cont["total"] += 1
    for topic in sorted(cross):
        c = cross[topic]
        total = c["total"]
        share_h = c["hawkish"] / total
        share_d = c["dovish"] / total
        tono = (c["hawkish"] - c["dovish"]) / total
        name = topicos.get(topic, "")
        print(f"  {topic} n={total:4} H={share_h:.1%} D={share_d:.1%} "
              f"tono={tono:+.3f} {name[:55]}")


def idea_ejes_tematicos(orientacion: list[dict]) -> None:
    """Idea 10: proporción por eje temático vs tono por reunión."""
    print()
    print("=" * 70)
    print("IDEA 10: ejes tematicos vs tono por reunion")
    print("=" * 70)
    evo = load(ANALISIS / "evolucion_topicos_modelo_por_reunion.csv")
    ejes = ("actividad_demanda_ciclo", "inflacion_expectativas_meta",
            "entorno_externo_commodities_economias", "mercado_laboral_empleo",
            "tipo_cambio_real_nominal", "tasas_interes_plazos")
    for eje in ejes:
        data = {row["meeting_id"]: float(row["proporcion_seis_ejes"])
                for row in evo if row.get("eje_tematico") == eje}
        pairs = [(data[row["meeting_id"]], float(row["tono_neto_general"]))
                 for row in orientacion if row["meeting_id"] in data]
        print(f"  corr {eje:45} vs tono: {correlation(pairs):+.3f}")


def idea_incertidumbre() -> None:
    """Idea 11: desacuerdo del ensamble y probabilidades baixas."""
    print()
    print("=" * 70)
    print("IDEA 11: desacuerdo -> error + prob<0.5")
    print("=" * 70)
    pred = load(ROOT / "data" / "predicciones_evaluacion_ciega.csv")
    agree_unanime = total_unanime = 0
    agree_dis = total_dis = 0
    for row in pred:
        if row["etiqueta_v3"] == "no_puedo_decidir":
            continue
        unanimous = len({row[f"pred_wc_m{i}"] for i in range(1, 6)}) == 1
        correct = row["pred_wc_600"] == row["etiqueta_v3"]
        if unanimous:
            total_unanime += 1
            agree_unanime += correct
        else:
            total_dis += 1
            agree_dis += correct
    print(f"  unanime: {agree_unanime}/{total_unanime}={agree_unanime / total_unanime:.3f}")
    if total_dis:
        print(f"  desacuerdo: {agree_dis}/{total_dis}={agree_dis / total_dis:.3f}")
    clas = load(ROOT / "resultados" / "clasificacion_wc600_9725.csv")
    low = [row for row in clas
           if max(float(row["prob_h_no_calibrada"]), float(row["prob_d_no_calibrada"]),
                  float(row["prob_n_no_calibrada"])) < 0.5]
    print(f"  prob max<0.5: {len(low)} ({len(low) / len(clas):.1%})")


def idea_longitud() -> None:
    """Idea 7: longitud vs error y conectores contrastivos."""
    print()
    print("=" * 70)
    print("IDEA 7: longitud vs error + conectores contrastivos")
    print("=" * 70)
    corpus = load(CORPUS)
    with_conn = sum(1 for row in corpus if CONNECTORS.search(row["texto"].lower()))
    print(f"  intervenciones con conector contrastivo: {with_conn} "
          f"({with_conn / len(corpus):.1%})")
    gold = load(ROOT / "data" / "evaluacion_ciega_gold.csv")
    pred = {row["intervencion_id"]: row
            for row in load(ROOT / "data" / "predicciones_evaluacion_ciega.csv")}
    pairs = []
    for row in gold:
        if row["etiqueta_v3"] == "no_puedo_decidir":
            continue
        prediction = pred.get(row["intervencion_id"])
        if prediction is not None:
            pairs.append((len(row["texto"]), prediction["pred_wc_600"] == row["etiqueta_v3"]))
    pairs.sort()
    total = len(pairs)
    for quartile in range(4):
        chunk = pairs[quartile * total // 4:(quartile + 1) * total // 4]
        acc = sum(correct for _, correct in chunk) / len(chunk)
        print(f"  Q{quartile + 1} len {chunk[0][0]}-{chunk[-1][0]} acc={acc:.3f}")


def idea_prevalencia() -> None:
    """Idea 12: precisión en prevalencia natural vs gold enriquecido."""
    print()
    print("=" * 70)
    print("IDEA 12: precision en prevalencia natural")
    print("=" * 70)
    pi = {"hawkish": 499 / 9724, "dovish": 360 / 9724, "neutral": 8865 / 9724}
    pred_h = pi["hawkish"] * 32 / 44 + pi["dovish"] * 1 / 21 + pi["neutral"] * 13 / 234
    pred_d = pi["hawkish"] * 2 / 44 + pi["dovish"] * 16 / 21 + pi["neutral"] * 13 / 234
    prec_h = pi["hawkish"] * 32 / 44 / pred_h
    prec_d = pi["dovish"] * 16 / 21 / pred_d
    print(f"  precision H: gold 0.696 -> natural {prec_h:.3f}")
    print(f"  precision D: gold 0.516 -> natural {prec_d:.3f}")


def idea_diccionario() -> None:
    """Idea 8: diccionario Gorodnichenko-style como baseline."""
    print()
    print("=" * 70)
    print("IDEA 8: diccionario baseline (Gorodnichenko-style simplificado)")
    print("=" * 70)
    lexicon_axes = ("inflacion", "actividad", "empleo", "desempleo", "crecimiento",
                    "demanda", "precios", "tipo de cambio", "tasa de interes",
                    "tasa de política", "politica monetaria")
    hawk_mod = ("subir", "aumentar", "elevar", "incrementar", "alza", "aumento",
                "restricti", "endurecer", "presion", "persistente", "elevada", "alta")
    dove_mod = ("bajar", "rebajar", "reducir", "disminuir", "recortar", "rebaja",
                "reduccion", "recorte", "expansiv", "estimulo", "baja")
    negation = ("no ", "nunca", "jamas", "sin ", "no se ", "no es", "no hay")
    gold = load(ROOT / "data" / "evaluacion_ciega_gold.csv")
    correct = total = 0
    for row in gold:
        if row["etiqueta_v3"] == "no_puedo_decidir":
            continue
        total += 1
        correct += (dict_score(row["texto"], lexicon_axes, hawk_mod, dove_mod, negation)
                    == row["etiqueta_v3"])
    print(f"  diccionario simple acc={correct}/{total}={correct / total:.3f}  (W+C+600: 0.856)")


def dict_score(text: str, axes: tuple, hawk: tuple, dove: tuple, negation: tuple) -> str:
    """Puntuar una intervención con un diccionario simplificado H/D/N."""
    parts = re.split(r"\b(pero|sin embargo|no obstante|aunque|si bien|;|,)\b", text.lower())
    hawk_score = dove_score = 0
    for part in parts:
        if not any(keyword in part for keyword in axes):
            continue
        has_hawk = any(keyword in part for keyword in hawk)
        has_dove = any(keyword in part for keyword in dove)
        negated = any(keyword in part for keyword in negation)
        if has_hawk and not has_dove:
            if negated:
                dove_score += 1
            else:
                hawk_score += 1
        elif has_dove and not has_hawk:
            if negated:
                hawk_score += 1
            else:
                dove_score += 1
    if hawk_score == 0 and dove_score == 0:
        return "neutral"
    if hawk_score > dove_score:
        return "hawkish"
    if dove_score > hawk_score:
        return "dovish"
    return "neutral"


def idea_rationale() -> None:
    """Idea 3: reuniones con cita available (probabilidad > 0,7)."""
    print()
    print("=" * 70)
    print("IDEA 3: rationale — reuniones con cita prob>0.7")
    print("=" * 70)
    clas = load(ROOT / "resultados" / "clasificacion_wc600_9725.csv")
    by_meeting: dict[str, list[dict]] = defaultdict(list)
    for row in clas:
        by_meeting[row["meeting_id"]].append(row)
    count = 0
    for rows in by_meeting.values():
        for row in rows:
            if float(row["prob_h_no_calibrada"]) > 0.7 or float(row["prob_d_no_calibrada"]) > 0.7:
                count += 1
                break
    print(f"  reuniones con cita prob>0.7 (H o D): {count}/132")


def idea_consejo_y_votos() -> None:
    """Idea 5: Consejo vs consejeros y votos vs etiqueta."""
    print()
    print("=" * 70)
    print("IDEA 5: Consejo vs consejeros + votos vs etiqueta")
    print("=" * 70)
    tabla = load(ANALISIS / "tabla_maestra.csv")
    by_meeting: dict[str, list[dict]] = defaultdict(list)
    for row in tabla:
        if row["etiqueta_analisis"] in LABELS:
            by_meeting[row["meeting_id"]].append(row)
    diffs = []
    for rows in by_meeting.values():
        consejo = [r for r in rows if r["actor"] == "Consejo del Banco Central de Chile"]
        consejeros = [r for r in rows if r["tipo_actor"] == "miembro_consejo"]
        if consejo and consejeros:
            diffs.append(tono_medio(consejo) - tono_medio(consejeros))
    diff_mean = statistics.mean(diffs)
    diff_sd = statistics.pstdev(diffs)
    over = sum(1 for diff in diffs if abs(diff) > 0.1)
    print(f"  diff Consejo-consejeros: media {diff_mean:+.4f} sd {diff_sd:.4f} "
          f"|diff|>0.1: {over}/{len(diffs)}")
    votos = load(ANALISIS / "base_votos_acta_actor.csv")
    mapping = {"subir": "hawkish", "bajar": "dovish", "mantener": "neutral"}
    agree = dis = 0
    for row in votos:
        action = row.get("voto_accion_final", "")
        label = row.get("etiqueta_analisis", "")
        if action in mapping and label in LABELS:
            if mapping[action] == label:
                agree += 1
            else:
                dis += 1
    acc = agree / (agree + dis)
    print(f"  voto_final vs etiqueta (misma intervencion): "
          f"agree {agree} disagree {dis} acc={acc:.3f}")


def tono_medio(rows: list[dict]) -> float:
    """Tono neto medio (H − D / n) de un conjunto de intervenciones."""
    hawkish = sum(1 for row in rows if row["etiqueta_analisis"] == "hawkish")
    dovish = sum(1 for row in rows if row["etiqueta_analisis"] == "dovish")
    return (hawkish - dovish) / len(rows)


def main() -> None:
    """Ejecutar el cotejo completo de las 12 ideas."""
    orientacion = [row for row in load(ANALISIS / "orientacion_reunion.csv")
                   if row["universo"] == "todas_las_intervenciones"]
    acuerdo = load(ANALISIS / "acuerdo_consejo_por_reunion.csv")
    idea_tpm_overlay(acuerdo, orientacion)
    idea_hawkometer(orientacion)
    idea_heatmap()
    idea_ejes_tematicos(orientacion)
    idea_incertidumbre()
    idea_longitud()
    idea_prevalencia()
    idea_diccionario()
    idea_rationale()
    idea_consejo_y_votos()


if __name__ == "__main__":
    main()
