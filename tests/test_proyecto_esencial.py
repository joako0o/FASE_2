import csv
import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestProyectoEsencial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tempfile import TemporaryDirectory
        from scripts.preparar_datos_web import prepare

        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.web = Path(tmp.name) / "datos_web"
        prepare(cls.web)

    def test_inventario_reducido(self):
        scripts = list((ROOT / "scripts").glob("*.py"))
        tests = list((ROOT / "tests").glob("test_*.py"))
        self.assertEqual({p.name for p in scripts},
                         {"modelo_final.py", "analisis_resultados.py", "preparar_datos_web.py",
                          "cotejo_fase3.py", "md_a_pdf.py"})
        self.assertEqual([p.name for p in tests], ["test_proyecto_esencial.py"])
        # Documentos principales: README.md en raíz + docs/ con índice, prácticas y las tres guías.
        docs = {p.name for p in (ROOT / "docs").glob("*.md")}
        self.assertEqual(docs, {"README.md", "PRACTICAS.md", "CODEBOOK.md",
                                "METODOLOGIA_Y_BENCHMARK.md", "RESULTADOS_LIMITACIONES.md",
                                "FASE3_COTEJO_IDEAS.md", "FASE3_PLAN_ENTREGA.md"})
        self.assertEqual({p.name for p in (ROOT / "docs" / "adr").glob("*.md")},
                         {"ADR-001-modelo-wc600.md", "ADR-002-nmf-k14.md", "ADR-003-cotejo-fase3.md"})

    def test_integridad(self):
        manifest = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))["sha256"]
        for name, expected in manifest.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected)

    def test_entrenamiento_final(self):
        with (ROOT / "data/entrenamiento_wc600.csv").open(encoding="utf-8", newline="") as f: rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1596)
        self.assertEqual(len({r["intervencion_id"] for r in rows}), 1596)
        expected = {1: 1494, 2: 1450, 3: 1453, 4: 1473, 5: 1466}
        self.assertEqual({i: sum(str(i) in r["miembros"].split("|") for r in rows) for i in range(1, 6)}, expected)
        with (ROOT / "data/evaluacion_ciega_gold.csv").open(encoding="utf-8", newline="") as f: gold = list(csv.DictReader(f))
        self.assertEqual(len(gold), 300)
        self.assertFalse({r["meeting_id"] for r in rows} & {r["meeting_id"] for r in gold})

    def test_resultado_y_benchmark(self):
        result = json.loads((ROOT / "data/resultados_evaluacion_ciega.json").read_text(encoding="utf-8"))
        self.assertEqual(result["decision"], "adoptar_wc_600")
        self.assertEqual(result["filas_evaluadas"], 299)
        self.assertAlmostEqual(result["modelos"]["wc_600"]["macro_f1"], 0.7462588094167041)
        benchmark = json.loads((ROOT / "data/benchmark_modelos.json").read_text(encoding="utf-8"))
        self.assertEqual(len(benchmark["modelos"]), 14)
        self.assertEqual(benchmark["modelo_formal_vigente"], "W+C+600")

    def test_clasificacion_completa(self):
        with (ROOT / "resultados/clasificacion_wc600_9725.csv").open(encoding="utf-8", newline="") as f: rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 9725)
        self.assertEqual(len({r["intervencion_id"] for r in rows}), 9725)
        self.assertEqual(len({r["topico_humano"] for r in rows}), 13)
        self.assertTrue(all(r["keywords_humano"] for r in rows))
        self.assertEqual({label: sum(r["prediccion_v3"] == label for r in rows) for label in ["hawkish", "dovish", "neutral"]}, {"hawkish": 513, "dovish": 380, "neutral": 8832})
        self.assertEqual(sum(r["acuerdo_miembros"] == "desacuerdo" for r in rows), 169)
        self.assertTrue(all(r["pred_relevancia_v3"] in {"0", "1"} and r["prob_relevancia_no_calibrada"] for r in rows))
        for r in rows[:100]: self.assertAlmostEqual(sum(float(r[c]) for c in ["prob_h_no_calibrada", "prob_d_no_calibrada", "prob_n_no_calibrada"]), 1.0)
        # El texto no debe estar duplicado en clasificacion_wc600_9725.csv
        self.assertNotIn("texto", rows[0])
        manifest = json.loads((ROOT / "resultados/manifest.json").read_text(encoding="utf-8"))["sha256"]
        for name, expected in manifest.items():
            self.assertEqual(hashlib.sha256((ROOT / "resultados" / name).read_bytes()).hexdigest(), expected)

    def test_analisis_y_modelos_persistidos(self):
        summary = json.loads((ROOT / "resultados/analisis_descriptivo/resumen.json").read_text(encoding="utf-8"))
        self.assertEqual((summary["filas_validas"], summary["no_decidibles"], summary["reuniones"]), (9724, 1, 132))
        self.assertEqual((summary["relevantes"], summary["irrelevantes"]), (7814, 1911))
        self.assertEqual((summary["topicos_humanos"], summary["topicos_modelo_nmf"], summary["topicos_nombres_auditados"], summary["topicos_nombre_confianza_media"], summary["oraciones_ajuste_topicos_modelo"]), (13, 14, 14, 4, 57452))
        self.assertEqual((summary["segmentacion_k_evaluados"], summary["segmentacion_k_seleccionado"], summary["segmentacion_k6_probado"], summary["segmentacion_k_hasta24_probado"]), ([6,8,10,12,14,16,18,20,22,24], 14, True, True))
        self.assertEqual((summary["ejes_radar_tematico"], summary["actores_aptos_radar"]), (6, 9))
        self.assertEqual((summary["filas_evolucion_topicos_reunion"], summary["filas_evolucion_topicos_anual"]), (792, 66))
        self.assertEqual((summary["acuerdos_consejo_extraidos"], summary["filas_base_votos_acta_actor"]), (132, 649))
        self.assertEqual((summary["votos_con_accion_extraida"], summary["votos_inferidos_por_unanimidad"], summary["votos_revisados_textualmente"], summary["votos_no_extraidos"], summary["votos_finales_con_magnitud_y_tpm"]), (516, 87, 45, 1, 648))
        self.assertFalse(summary["embeddings_generados"])
        with (ROOT / "resultados/analisis_descriptivo/tabla_maestra.csv").open(encoding="utf-8", newline="") as f: master = list(csv.DictReader(f))
        self.assertEqual(len(master), 9725)
        self.assertTrue(all(r["orden_habla"] and r["subindice"] and r["tipo_actor"] for r in master))
        self.assertEqual({r["tipo_actor"] for r in master}, {"miembro_consejo", "staff_tecnico", "hacienda_gobierno", "consejo_institucional"})
        # El texto no debe estar duplicado en tabla_maestra.csv
        self.assertNotIn("texto", master[0])
        topic_method = json.loads((ROOT / "resultados/analisis_descriptivo/topicos_modelo_metodo.json").read_text(encoding="utf-8"))
        self.assertEqual((topic_method["metodo"], topic_method["n_topicos"], topic_method["columnas_humanas_usadas"]), ("NMF sobre TF-IDF de oraciones", 14, []))
        with (ROOT / "resultados/analisis_descriptivo/auditoria_nombres_topicos_nmf.csv").open(encoding="utf-8", newline="") as f: audited_topics = list(csv.DictReader(f))
        self.assertEqual((len(audited_topics), sum(r["confianza_nombre"] == "media" for r in audited_topics)), (14, 4))
        self.assertEqual(next(r["nombre_auditado"] for r in audited_topics if r["topico_modelo"] == "tema_nmf_14"), "Magnitudes en puntos base: TPM y diferenciales")
        radar_method = json.loads((ROOT / "resultados/analisis_descriptivo/radar_tematico_metodo.json").read_text(encoding="utf-8"))
        self.assertEqual(len(radar_method["ejes_componentes_nmf"]), 6)
        self.assertTrue({"tema_nmf_05", "tema_nmf_14"}.issubset(radar_method["componentes_excluidos"]))
        segmentation = json.loads((ROOT / "resultados/analisis_descriptivo/segmentacion_nmf_seleccion.json").read_text(encoding="utf-8"))
        self.assertEqual((segmentation["k_evaluados"], segmentation["k_seleccionado"], segmentation["k6_probado"], segmentation["k_hasta_24_probado"]), ([6,8,10,12,14,16,18,20,22,24], 14, True, True))
        with (ROOT / "resultados/analisis_descriptivo/segmentacion_nmf_benchmark.csv").open(encoding="utf-8", newline="") as f: segmentation_rows = list(csv.DictReader(f))
        self.assertEqual(len(segmentation_rows), 10)
        self.assertGreater(float(segmentation_rows[0]["prevalencia_maxima"]), 0.45)
        self.assertLess(float(segmentation_rows[4]["prevalencia_maxima"]), 0.15)
        self.assertLess(float(segmentation_rows[-1]["diversidad_top10"]), 0.92)
        evolution_method = json.loads((ROOT / "resultados/analisis_descriptivo/evolucion_topicos_modelo_metodo.json").read_text(encoding="utf-8"))
        self.assertEqual((evolution_method["unidad"], len(evolution_method["ejes_componentes_nmf"])), ("Acta/reunión y año", 6))
        for name in ["indices_actor_por_anio.csv", "topicos_modelo_nmf.csv", "asignacion_topicos_modelo_nmf.csv", "topicos_modelo_por_reunion.csv", "auditoria_nombres_topicos_nmf.csv", "segmentacion_nmf_benchmark.csv", "segmentacion_nmf_k6_topicos.csv", "segmentacion_nmf_unidades.csv", "radar_tematico_actores.csv", "radar_tematico_actores_ancho.csv", "radar_tematico_metodo.json", "evolucion_topicos_modelo_por_reunion.csv", "evolucion_topicos_modelo_anual.csv", "evolucion_topicos_modelo_resumen.csv", "vocabulario_frecuente_por_actor.csv", "vocabulario_distintivo_por_actor.csv", "acuerdo_consejo_por_reunion.csv", "base_votos_acta_actor.csv"]:
            self.assertTrue((ROOT / "resultados/analisis_descriptivo" / name).is_file())
        with (ROOT / "resultados/analisis_descriptivo/base_votos_acta_actor.csv").open(encoding="utf-8", newline="") as f: votes = list(csv.DictReader(f))
        self.assertEqual(len(votes), 649)
        self.assertEqual(len({r["meeting_id"] for r in votes}), 132)
        self.assertEqual({r["acuerdo_accion"] for r in votes}, {"subir", "bajar", "mantener"})
        self.assertTrue(all(r["voto_accion"] and r["voto_accion_con_inferencia"] and r["voto_accion_final"] and r["fuente_voto_final"] for r in votes))
        self.assertEqual(sum(r["voto_accion_final"] == "no_extraido" for r in votes), 1)
        self.assertTrue(all(r["voto_magnitud_pb_final"] and r["voto_tpm_objetivo_final"] for r in votes if r["voto_accion_final"] != "no_extraido"))
        self.assertEqual(sum(r["fuente_voto_final"] == "revision_textual_asistida" for r in votes), 45)
        self.assertEqual(sum(r["coincide_final_con_acuerdo"] == "no" for r in votes), 9)
        with (ROOT / "data/revision_votos_actores.csv").open(encoding="utf-8", newline="") as f: reviewed_votes = list(csv.DictReader(f))
        self.assertEqual((len(reviewed_votes), sum(r["voto_accion_revision"] == "no_extraido" for r in reviewed_votes)), (46, 1))
        with (ROOT / "resultados/analisis_descriptivo/acuerdo_consejo_por_reunion.csv").open(encoding="utf-8", newline="") as f: agreements = list(csv.DictReader(f))
        self.assertEqual(len(agreements), 132)
        self.assertTrue(all(r["acuerdo_accion"] in {"subir", "bajar", "mantener"} and r["acuerdo_tpm_objetivo"] for r in agreements))
        model_manifest = json.loads((ROOT / "modelos/wc600/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(model_manifest["archivos_sha256"]), 5)
        for name, expected in model_manifest["archivos_sha256"].items(): self.assertEqual(hashlib.sha256((ROOT / "modelos/wc600" / name).read_bytes()).hexdigest(), expected)
        analysis_manifest = json.loads((ROOT / "resultados/analisis_descriptivo/manifest.json").read_text(encoding="utf-8"))["sha256_salidas"]
        for name, expected in analysis_manifest.items(): self.assertEqual(hashlib.sha256((ROOT / "resultados/analisis_descriptivo" / name).read_bytes()).hexdigest(), expected)

    def test_paquete_web(self):
        web = self.web
        manifest = json.loads((web / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["version"], manifest["periodo"]), ("datos_web_v1", [2005, 2015]))
        for name, metadata in manifest["archivos"].items():
            path = web / name
            self.assertEqual((path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest()), (metadata["bytes"], metadata["sha256"]))
        topics = json.loads((web / "topicos.json").read_text(encoding="utf-8"))["topicos"]
        meetings = json.loads((web / "reuniones.json").read_text(encoding="utf-8"))["reuniones"]
        act_index = json.loads((web / "actas/index.json").read_text(encoding="utf-8"))["reuniones"]
        self.assertEqual((len(topics), len(meetings), len(act_index)), (14, 132, 132))
        self.assertEqual(sum(row["n_intervenciones"] for row in act_index), 9725)
        self.assertEqual(len(list((web / "actas").glob("20??.json"))), 11)

    def test_readme_documenta_formulas(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for formula in ["operatorname{tfidf}", "MacroF1", "F1_{HD}", "tono neto general", "balance direccional", "cobertura direccional", "log-odds", "bootstrap", "orientacion_*.csv", "fuente_magnitud_pb", "fuente_tpm_objetivo"]:
            self.assertIn(formula, text)
        with (ROOT / "data/actores_metadata.csv").open(encoding="utf-8", newline="") as f: actors = list(csv.DictReader(f))
        self.assertEqual(len(actors), 55)
        self.assertEqual(sum(r["verificado"] == "True" for r in actors), 3)

    def test_script_verifica(self):
        spec = importlib.util.spec_from_file_location("modelo_final", ROOT / "scripts/modelo_final.py")
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        self.assertEqual(module.verificar()["estado"], "íntegro")
        self.assertEqual(module.CHAR["ngram_range"], (3, 5))
        self.assertEqual(module.LR["C"], 2.0)


    def test_comparaciones_consejo(self):
        import pandas as pd
        from scripts.analisis_resultados import OUT
        meetings = pd.read_csv(OUT/'consejeros_por_reunion.csv')
        pairs = pd.read_csv(OUT/'comparacion_consejeros.csv')
        annual = pd.read_csv(OUT/'orientacion_anio.csv')
        master = pd.read_csv(OUT/'tabla_maestra.csv')
        for u, group in meetings.groupby('universo'):
            matrix = group.pivot(index='meeting_id',columns='actor',values='score')
            for row in group.itertuples():
                peers = matrix.loc[row.meeting_id].drop(row.actor).dropna()
                self.assertEqual(len(peers),row.n_pares)
                self.assertAlmostEqual(row.score_relativo,row.score-peers.mean())
            comparisons = pairs[pairs.universo.eq(u)]
            self.assertEqual(len(comparisons),36)
            self.assertEqual(comparisons.diferencia_compartidas.isna().sum(),10)
            for row in comparisons.itertuples():
                common = matrix[[row.actor_a,row.actor_b]].dropna()
                self.assertEqual(len(common), row.n_compartidas)
                if common.empty:
                    self.assertTrue(pd.isna(row.diferencia_compartidas))
                else:
                    self.assertAlmostEqual(row.diferencia_compartidas,
                                           common[row.actor_a].mean()-common[row.actor_b].mean())
            external = master[~master.usado_en_entrenamiento & master.etiqueta_analisis.ne('no_puedo_decidir')]
            if u=='intervenciones_relevantes':
                external = external[external.relevancia_analisis.eq(1)]
            for row in annual[annual.universo.eq(u)].itertuples():
                scores = external.loc[external.anio.eq(row.anio),'score_hd_continuo']
                self.assertEqual(len(scores),row.n_sin_entrenamiento)
                self.assertAlmostEqual(scores.mean(),row.score_sin_entrenamiento)
        web = json.loads((self.web/'actores.json').read_text())
        self.assertEqual(len(web['comparacion_consejeros']),72)
        self.assertEqual(len(web['consejeros_por_reunion']),len(meetings))
        for pair in web['comparacion_consejeros']:
            if not pair['n_compartidas']:
                self.assertIsNone(pair['diferencia_compartidas'])
                self.assertIsNone(pair['diferencia_efectos_fijos'])
            else:
                self.assertGreater(pair['error_estandar_ef_cr0_reunion'], 0)
                self.assertLess(pair['compartidas_boot_p025'],pair['compartidas_boot_p975'])

    def test_escala_radar_publicada(self):
        import pandas as pd
        from scripts.analisis_resultados import OUT
        radar = pd.read_csv(OUT / 'radar_tematico_actores.csv')
        score = 'puntaje_fifa_percentil_0_100'
        eligible = radar.muestra_apta_radar
        self.assertTrue(radar.loc[~eligible, score].isna().all())
        self.assertEqual(radar.loc[eligible].shape[0], 54)
        for _, group in radar.loc[eligible].groupby('eje_radar'):
            self.assertEqual(group.actor.nunique(), 9)
            shares = group.proporcion_seis_ejes
            for row in group.itertuples():
                below = shares.lt(row.proporcion_seis_ejes).sum()
                tied = shares.eq(row.proporcion_seis_ejes).sum() - 1
                self.assertAlmostEqual(getattr(row, score), 12.5 * (below + tied / 2))
                self.assertAlmostEqual(row.indice_especializacion_base100,
                                       100 * row.proporcion_seis_ejes / row.proporcion_corpus)
        meta = json.loads((self.web / 'metodologia.json').read_text())
        self.assertTrue(any('12,5 puntos gráficos' in msg for msg in meta['advertencias']))

    def test_contraste_nmf(self):
        import pandas as pd
        from scripts.analisis_resultados import OUT
        rows = pd.read_csv(OUT/'contraste_nmf.csv')
        sampled = rows[rows.muestra.gt(0)]
        self.assertEqual(sampled.groupby('k').mercado_laboral_top10.sum().to_dict(),
                         {12:0, 13:1, 14:3, 15:5, 16:5, 18:5})
        self.assertTrue((rows.coseno_minimo <= rows.coseno_medio + 1e-12).all())
        full = rows[(rows.k == 14) & (rows.muestra == 0)]
        self.assertEqual(len(full.drop_duplicates(['solver','alpha'])), 4)
        self.assertGreater(full.coseno_minimo.min(), .97)

    def test_efectos_fijos(self):
        import numpy as np
        import pandas as pd
        from scripts.analisis_resultados import council_fixed_effects
        matrix = pd.DataFrame([[1., 3., np.nan], [np.nan, 7., 8.], [4., 6., 7.]], columns=list('ABC'))
        for order in ['ABC', 'CAB']:
            beta, influence = council_fixed_effects(matrix[list(order)])
            self.assertAlmostEqual(beta.C-beta.A, 3.)
            self.assertAlmostEqual(np.linalg.norm(influence.C-influence.A), 0.)
        with self.assertRaises(ValueError):
            council_fixed_effects(pd.DataFrame([[1.,np.nan],[np.nan,2.]]))

    def test_desempate(self):
        from scripts.modelo_final import vote
        self.assertEqual(vote(['neutral','dovish','hawkish','neutral','hawkish']), 'hawkish')
        self.assertEqual(vote(['neutral','dovish','hawkish','neutral','dovish']), 'dovish')

    def test_universos(self):
        import pandas as pd
        from scripts.analisis_resultados import OUT, LABELS, export_indices
        from tempfile import TemporaryDirectory

        data = pd.read_csv(OUT/'tabla_maestra.csv', dtype=str, keep_default_na=False)
        valid = data[data.etiqueta_analisis.isin(LABELS)]
        with TemporaryDirectory() as folder:
            export_indices(data, Path(folder))
            for dimension, keys in [('anio',['anio']), ('reunion',['meeting_id']),
                                    ('actor',['actor']), ('actor_anio',['actor','tipo_actor','anio'])]:
                name = f'orientacion_{dimension}.csv'
                table = pd.read_csv(OUT/name)
                pd.testing.assert_frame_equal(table, pd.read_csv(Path(folder)/name))
                for u, n in [('todas_las_intervenciones',9724), ('intervenciones_relevantes',7813)]:
                    rows = table[table.universo.eq(u)]
                    self.assertEqual(rows.n_intervenciones.sum(), n)
                    subset = valid if n==9724 else valid[valid.relevancia_analisis.eq('1')]
                    counts = subset.groupby(keys+['etiqueta_analisis']).size().unstack(fill_value=0)
                    indexed = rows.astype({k:str for k in keys}).set_index(keys).sort_index()
                    self.assertEqual(indexed.index.tolist(),counts.index.tolist())
                    for label in LABELS:
                        self.assertEqual(indexed['n_'+label].tolist(),counts[label].tolist())
                    self.assertTrue((rows.n_intervenciones==rows.n_gold_evaluacion_ciega +
                                     rows.n_etiqueta_validada_entrenamiento+rows.n_prediccion_wc600).all())
                    self.assertTrue(rows.loc[rows.n_direccionales.eq(0),'balance_direccional'].isna().all())

    def test_extraccion_tpm(self):
        import math
        from scripts.analisis_resultados import action_after, OUT
        cases = [
            ('mantener la TPM. La inflación se sitúa en 3%.',0,None),
            ('bajar la tasa. El diferencial aumentó 75 puntos base.',None,None),
            ('bajar la TPM a un nivel de 0,50%',None,.5),
            ('mantener en 0,50% anual. Otro cambio de 25 puntos base',0,.5),
            ('bajar la TPM a 50 pb',None,.5),
            ('reducir la tasa a su nivel mínimo de 50 puntos base',None,.5),
            ('bajar la tasa en 50 puntos base, para dejarla en 1,25%',50,1.25),
            ('un alza de 25 puntos base en la TPM. La inflación en 3%',25,None),
        ]
        for text, change, target in cases:
            result = action_after('Vota por '+text, 'vota')
            for field, expected in [('magnitud_pb',change),('tpm_objetivo',target)]:
                if expected is None:
                    self.assertTrue(math.isnan(result[field]))
                else:
                    self.assertEqual(result[field],expected)
        with (OUT/'base_votos_acta_actor.csv').open(encoding='utf8') as f:
            votes = list(csv.DictReader(f))
        self.assertEqual(sum(r['consistencia_aritmetica']=='compatible' for r in votes),643)
        for row in votes:
            for prefix in ('acuerdo','voto'):
                action = row['acuerdo_accion' if prefix=='acuerdo' else 'voto_accion_final']
                magnitude = row[prefix+'_magnitud_pb_final']
                target = row['acuerdo_tpm_objetivo' if prefix=='acuerdo' else 'voto_tpm_objetivo_final']
                if action=='mantener':
                    self.assertEqual(float(magnitude),0)
                if row['acuerdo_tpm_previa'] and action!='no_extraido':
                    delta = float(magnitude)*{'subir':1,'bajar':-1,'mantener':0}[action]
                    self.assertAlmostEqual(float(target),float(row['acuerdo_tpm_previa'])+delta/100)
        targets = {(r['meeting_id'],r['actor']):r['voto_tpm_objetivo_final'] for r in votes}
        self.assertEqual(float(targets['RPM-2009-02-12','Sebastián Claro Edwards']),5.25)
        self.assertEqual(float(targets['RPM-2011-05-12','Manuel Marfán Lewis']),4.75)
        self.assertEqual(float(targets['RPM-2005-11-10','María Elena Ovalle Molina']),4.50)

    def test_comparacion_decisiones(self):
        from collections import Counter
        meetings = json.loads((self.web / 'reuniones.json').read_text())['reuniones']
        web = {(m['meeting_id'], v['actor']): v for m in meetings for v in m['votos']}
        with (ROOT/'resultados/analisis_descriptivo/base_votos_acta_actor.csv').open(encoding='utf8') as f:
            votes = list(csv.DictReader(f))
        self.assertEqual(len(web), len(votes))
        self.assertEqual(Counter(r['coincide_decision_completa'] for r in votes),
                         {'si': 632, 'no': 11, 'no_determinado': 6})
        for row in votes:
            v = web[row['meeting_id'], row['actor']]
            for field in ['direccion', 'magnitud', 'tpm_objetivo', 'decision_completa']:
                self.assertEqual(v['coincide_'+field], row['coincide_'+field])
            self.assertEqual(v['coincide_direccion'], row['coincide_final_con_acuerdo'])
            self.assertEqual(v['depende_del_acuerdo'], row['depende_del_acuerdo']=='True')
        for key in [('RPM-2009-02-12','Sebastián Claro Edwards'), ('RPM-2011-05-12','Manuel Marfán Lewis')]:
            self.assertEqual(web[key]['coincide_direccion'], 'si')
            for field in ['magnitud','tpm_objetivo','decision_completa']:
                self.assertEqual(web[key]['coincide_'+field], 'no')

    def test_cargos_institucionales(self):
        from scripts.analisis_resultados import actor_type, CORPUS, OUT
        from collections import Counter
        for title in ('Ministra de Hacienda', 'Ministro de Hacienda', 'Subsecretaria de Hacienda'):
            for suffix in ('', ' (S)'):
                self.assertEqual(actor_type(title + suffix), 'hacienda_gobierno')
        for title in ('Fiscal y Ministro de Fe', 'Fiscal y Ministro de Fe (S)'):
            self.assertEqual(actor_type(title), 'staff_tecnico')
        with self.assertRaisesRegex(ValueError, 'Cargo sin clasificación'):
            actor_type('Ministro sin identificar')
        with CORPUS.open(encoding='utf8') as f:
            titles = {r['intervencion_id']:r['cargo'] for r in csv.DictReader(f)}
        with (OUT/'tabla_maestra.csv').open(encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(Counter(r['tipo_actor'] for r in rows), {
            'staff_tecnico':3724, 'hacienda_gobierno':460,
            'miembro_consejo':5038, 'consejo_institucional':503})
        for row in rows:
            title = titles[row['intervencion_id']]
            self.assertEqual(row['tipo_actor'], actor_type(title))
            self.assertEqual(row['tipo_actor']=='hacienda_gobierno', 'Hacienda' in title)

    def test_dispersion_por_reunion(self):
        from collections import defaultdict
        from statistics import fmean, stdev
        scores = defaultdict(lambda: defaultdict(list))
        with (ROOT/'resultados/analisis_descriptivo/tabla_maestra.csv').open(encoding='utf8') as f:
            for r in csv.DictReader(f):
                if r['tipo_actor']=='miembro_consejo' and r['etiqueta_analisis']!='no_puedo_decidir':
                    scores[r['meeting_id']][r['actor']].append(float(r['score_hd_continuo']))
        for meeting in json.loads((self.web/'reuniones.json').read_text())['reuniones']:
            groups = scores[meeting['meeting_id']].values()
            self.assertEqual(meeting['n_intervenciones_dispersion'],sum(map(len,groups)))
            self.assertAlmostEqual(meeting['dispersion_score_actores'],stdev(map(fmean,groups)),places=6)

    def test_perfiles_por_funcion(self):
        from collections import Counter
        profiles = json.loads((self.web/'actores.json').read_text())['actores']
        lookup = {r['perfil_id']: r for r in profiles}
        self.assertEqual(len(lookup), 61)
        self.assertEqual(len({r['persona_id'] for r in profiles}), 55)
        self.assertEqual(len({(r['actor'], r['tipo_actor']) for r in profiles}), 61)
        counts = Counter()
        for path in (self.web/'actas').glob('20??.json'):
            for meeting in json.loads(path.read_text())['reuniones']:
                for row in meeting['intervenciones']:
                    profile = lookup[row['perfil_id']]
                    for key in ('persona_id','actor_id','actor','tipo_actor'):
                        self.assertEqual(row[key],profile[key])
                    if row['orientacion'] != 'ND':
                        counts[row['perfil_id']] += 1
        self.assertEqual(sum(counts.values()),9724)
        for r in profiles:
            self.assertEqual(counts[r['perfil_id']],r['n_intervenciones'])
            self.assertEqual(sum(y['n_intervenciones'] for y in r['serie_anual']),r['n_intervenciones'])
            self.assertEqual(len(r['radar']),6)
            self.assertEqual(len({x['eje_radar'] for x in r['radar']}),6)
            for item in r['serie_anual']+r['radar']+r['topicos_principales']:
                self.assertEqual(item['tipo_actor'],r['tipo_actor'])
            if r['n_hawkish'] + r['n_dovish']:
                self.assertIsInstance(r['balance_direccional'],(int,float))
            else:
                self.assertIsNone(r['balance_direccional'])

    def test_modalidad_acuerdo(self):
        from collections import Counter
        from scripts.analisis_resultados import agreement_type
        vote = 'El Consejo acordó por mayoría mantener la TPM.'
        unanimous = 'Por votación unánime, el Consejo acuerda bajar la tasa.'
        self.assertEqual(agreement_type([vote]), 'mayoria')
        self.assertEqual(agreement_type([unanimous]), 'unanimidad')
        self.assertEqual(agreement_type([vote, unanimous]), 'no_indicado')
        self.assertEqual(agreement_type(['El Consejo acordó mantener la TPM. La mayoría de los precios subió.']), 'no_indicado')
        self.assertEqual(agreement_type(['El Consejo aprobó por unanimidad el presupuesto.']), 'no_indicado')
        meetings = json.loads((self.web/'reuniones.json').read_text())['reuniones']
        self.assertEqual(Counter(m['acuerdo_tipo_textual'] for m in meetings),
                         {'mayoria':1, 'unanimidad':82, 'no_indicado':49})
        for m in meetings:
            if m['acuerdo_tipo_textual']=='mayoria':
                self.assertEqual(m['meeting_id'],'RPM-2006-01-12')
            for v in m['votos']:
                if v['fuente_voto_final']=='inferido_de_unanimidad_textual':
                    self.assertEqual(m['acuerdo_tipo_textual'],'unanimidad')

    def test_formulas_tematicas(self):
        import numpy as np
        import pandas as pd
        from scripts.analisis_resultados import OUT, normalized_pmi, topic_entropy
        self.assertEqual(normalized_pmi(2, 2, 0, 4), -1)
        self.assertAlmostEqual(normalized_pmi(2, 2, 1, 4), 0)
        self.assertAlmostEqual(normalized_pmi(2, 2, 2, 4), 1)
        self.assertAlmostEqual(normalized_pmi(2, 2, 1, 8), 1/3)
        entropy = topic_entropy(np.array([[0., 0.], [1., 0.], [.5, .5]]))
        np.testing.assert_allclose(entropy, [np.nan, 0, 1])
        topics = pd.read_csv(OUT/'asignacion_topicos_modelo_nmf.csv')
        weights = topics.filter(regex='^peso_tema_').to_numpy()
        np.testing.assert_allclose(topic_entropy(weights), topics.entropia_topicos, atol=1e-12)
        self.assertEqual(topics.entropia_topicos.isna().sum(), 80)
        self.assertTrue(topics.entropia_topicos.dropna().between(0, 1).all())

    def test_prior_lexico_local(self):
        import math
        import numpy as np
        from scipy.sparse import csr_matrix
        from scripts.analisis_resultados import log_odds
        # A=(3,1), B=(1,1); suavizado (5,3) y masa 1000 -> (625,375).
        mask = np.array([True,False])
        result = log_odds(csr_matrix([[3,1],[1,1]]), mask, ~mask, ['x','y'], 'a','b', top=1)
        x = result.set_index('ngram').loc['x']
        delta = math.log(628/376) - math.log(626/376)
        self.assertAlmostEqual(x.log_odds, delta)
        self.assertAlmostEqual(x.z_score, delta/math.sqrt(1/628 + 1/626))

    def test_sensibilidad_prior(self):
        import math
        import numpy as np
        import pandas as pd
        from scipy.sparse import csr_matrix
        from scripts.analisis_resultados import log_odds, OUT
        mask = np.array([True,False])
        args = (csr_matrix([[3,1,0],[1,1,0]]), mask, ~mask, ['x','y','vacio'], 'a','b')
        # Con prior empírico (4,2), odds para x: 7/3 frente a 5/3.
        empirical = log_odds(*args, top=1, prior_mass=None).set_index('ngram')
        self.assertAlmostEqual(empirical.at['x','log_odds'], math.log(7/5))
        self.assertNotIn('vacio', empirical.index)
        with self.assertRaises(ValueError):
            log_odds(*args, prior_mass=0)
        vocab = pd.read_csv(OUT/'vocabulario_distintivo_por_actor.csv')
        flags = vocab[['top20_masa_100','top20_masa_10000','top20_prior_empirico']]
        self.assertEqual(flags.sum().tolist(), [540,527,330])
        self.assertEqual(flags.all(axis=1).sum(),330)

    def test_descomposicion_tono(self):
        import pandas as pd
        from scripts.analisis_resultados import add_indices
        for labels in [['hawkish'] + ['neutral']*99, ['dovish','neutral','hawkish','dovish']]:
            rows = pd.DataFrame({'etiqueta_analisis':labels, 'score_hd_continuo':0.0})
            result = add_indices(rows)
            expected = (labels.count('hawkish')-labels.count('dovish'))/len(labels)
            self.assertAlmostEqual(result.tono_neto_general, expected)
            self.assertAlmostEqual(result.balance_direccional*result.cobertura_direccional, expected)

    def test_temas_y_web(self):
        web = self.web
        series = json.loads((web/'series_generales.json').read_text())['orientacion_por_universo']
        self.assertEqual(len(series),22)
        no_mass = 0
        for path in (web/'actas').glob('20??.json'):
            for m in json.loads(path.read_text())['reuniones']:
                for r in m['intervenciones']:
                    if not any(r['nmf']['pesos']) and r['orientacion']!='ND':
                        no_mass += 1
                        self.assertIsNone(r['nmf']['principal'])
                        self.assertIsNone(r['nmf']['entropia'])
        self.assertEqual(no_mass,80)
        for dimension in ['actor','anio','reunion']:
            with (ROOT/f'resultados/analisis_descriptivo/topicos_modelo_por_{dimension}.csv').open(encoding='utf8') as f:
                self.assertEqual(sum(int(r['n_dominante']) for r in csv.DictReader(f)),9724-no_mass)


if __name__ == '__main__':
    unittest.main()
