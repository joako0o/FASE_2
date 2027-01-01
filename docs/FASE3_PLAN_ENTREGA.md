# Fase 3 — Plan y handoff para la sección de resultados

> **Para**: un agente que implementa la sección de resultados de la página web
> Fase 3 (scrollytelling). **De qué trata**: cómo y por qué construir la
> sección de resultados, y de dónde sacar cada dato.
>
> **Prerrequisito**: leer [FASE3_COTEJO_IDEAS.md](FASE3_COTEJO_IDEAS.md)
> (las 12 ideas probadas) y [PRACTICAS.md](PRACTICAS.md) (convenciones del repo).
> El cotejo ya está hecho: no repitas los cálculos, úsalos.

---

## 1. Contexto y objetivo

El proyecto clasifica la **postura monetaria** (hawkish/dovish/neutral) de
9.725 intervenciones del Banco Central de Chile (2005–2015), en 132 reuniones.
La Fase 3 es una **página web scrollytelling** de resultados.

**Página actual de referencia**:
https://joako0o.github.io/D3-test-/

Ya existe una página con:
- **Metodología completa** (universo, criterio H/D/N, modelo de dos etapas,
  evaluación ciega con métricas y caveats).
- **Demo de una intervención** con resaltado hawkish/dovish (hero conceptual).
- **Curva anual de tono** ("la chispa que recorre once años"), 2005→2015,
  con participación por año.
- **Patrón scrollytelling ya implementado**: gráfico fijo con captions al
  costado, una idea por scroll.

**Problema de la página actual**: la sección de *resultados* es **solo la
curva anual**, que es una **descripción** (el tono fue hawkish en 2005,
dovish en 2014…), no una **medición validada**. Los hallazgos del cotejo —
la razón para confiar en el índice — **no están en la página**.

**Objetivo del handoff**: convertir la sección de resultados de "descripción"
a **"medición con decomposición y contexto"**, añadiendo la validación TPM,
el heatmap de temas, la dispersión de consejeros, un explorador por reunión
y el banner de prevalencia.

---

## 2. Intuiciones (el porqué de cada decisión)

### I1. La curva anual debe estar anclada a una validación, no ser solo descripción
La intuición central: un dashboard comercial (MacroMicro/Hawkometer) muestra
un índice y punto. **La diferencia de este proyecto**: el índice puede
**comprobarse contra la TPM que el Consejo realmente decide**. La curva anual
de tono correlaciona **0,484** con la magnitud firmada de los acuerdos.
Superponer la TPM decideda sobre la curva transforma una descripción en una
**medición**. Esta ancla es el **bloque 1** y el de mayor impacto.

### I2. Un índice -10/+10, no un número crudo
El tono por reunión va de **-0,214 a +0,245**. Multiplicar por 40 da
**-8,6 a +9,8**, que **encaja perfectamente en -10/+10** sin forzar. Un índice
unificado es mucho más legible que tres métricas sueltas (tono, balance,
cobertura). Añadir un **shift** (3 reuniones vs 6) marca los giros reales
(2009 crisis dovish, 2015 giro hawkish).

### I3. "Solo la inflación mueve la postura"
El heatmap stance × tema (14 tópicos NMF) muestra que **solo la inflación
(tono +0,139) y las magnitudes en pb (+0,173)** son direccionales; todo lo
demás ≈ 0. Es una frase contundente y verificable: la postura direccional nace
de la inflación, no del discurso general. Es el **bloque 3**.

### I4. La incertidumbre debe verse, no ocularse
El gold es una **muestra enriquecida**, no de prevalencia natural. Aplicando
la matriz de confusión a la prevalencia real, la precisión cae de
**H 0,696→0,416** y **D 0,516→0,347**. Mostrar **score continuo + prob +
desacuerdo** (unánime 0,868 vs desacuerdo 0,583) hace la página **más
creíble**, no menos. Es el **banner** (bloque 6) y el **flag** del explorador
(bloque 5).

### I5. El explorador baja del patrón a la voz concreta
La curva anual deja clic en un año; el explorador debe permitir **bajar a una
reunión concreta** y ver **2 citas literales** con actor + prob, más el flag
de incertidumbre. Las citas deben extraer la **oración con keyword TPM**
(subir/bajar/mantener/inflación), no el inicio del texto (que es boilerplate).

### I6. No tocar lo que ya funciona
La metodología, la demo de una intervención y la curva anual ya están bien.
**No reemplazarlas**: añadir la validación sobre la curva existente y los
bloques faltantes. El patrón scrollytelling (gráfico fijo + captions) ya
está implementado; seguirlo.

### I7. Honestidad inferencial, no causalidad
Nada de la sección puede sugerir que el índice causa la TPM, mide preferencias
privadas o habilidad. Los índices son **descriptivos**. El radar es de
**énfasis temático relativo**, no de competencia. Esta regla aplica a todos
los blocks.

---

## 3. Plan (pasos ordenados)

El orden es **de mayor impacto y menor riesgo a mayor esfuerzo**. Cada paso
es independiente y puede entregarse por separado.

### Paso 1 — Ancla TPM sobre la curva anual (bloque 1) — prioridad máxima
- **Qué**: sobre la curva anual de tono ya existente, superponer la **TPM
  decideda** del Consejo y mostrar la corr 0,484. Re-escala la curva a
  **-10/+10** y marca los **shifts** (2009, 2015).
- **Por qué primero**: es el gap más grande, el de mayor impacto narrativo,
  y consume datos que ya están en `datos_web/reuniones.json`.
- **Entregable**: un gráfico de líneas (índice -10/+10 por reunión) con la
  TPM decideda como markers/segmentos, caption con "corr 0,484".

### Paso 2 — Citas literales rationale (bloque 2)
- **Qué**: 3 intervenciones reales con **citación extraída** (oración con
  keyword TPM), actor + probabilidad. No el inicio del texto.
- **Por qué**: genera confianza; el hero actual es solo una "demo conceptual".
- **Entregable**: cards con cita, actor, prob, y fuente (reunión/fecha).

### Paso 3 — Heatmap stance × tema (bloque 3)
- **Qué**: heatmap de los **6 ejes** (no los 14 tópicos) × {H, D, N}, con
  tono neto por eje.
- **Por qué**: la frase "solo la inflación mueve la postura" es verificable
  y contundente.
- **Entregable**: heatmap 6×3 con los ejes ordenados y el tono como label.

### Paso 4 — Consejo vs consejeros + dispersión (bloque 4)
- **Qué**: por reunión, la línea del **Consejo institucional** + **banda de
  dispersión** de los consejeros, **con n visible**.
- **Por qué**: hay dispersión real (spread medio 0,256, max 0,875); el
  Consejo institucional es una voz entre muchas (n=2-3 por reunión, ruidoso).
- **Entregable**: gráfico de dispersión por reunión, sin rankear al Consejo
  institucional.

### Paso 5 — Explorador por reunión (bloque 5)
- **Qué**: explorador interactivo por reunión con índice, TPM decideda, 2
  citas rationale, prob, y **flag de incertidumbre** (desacuerdo del
  ensamble / prob < 0,5).
- **Por qué**: permite el descenso del patrón a la voz concreta.
- **Entregable**: selector de reunión + ficha con los elementos.

### Paso 6 — Banner de prevalencia + metodología (bloque 6)
- **Qué**: banner que quantifica la **precisión en prevalencia natural**
  (H 0,416, D 0,347 vs gold 0,696/0,516) + diccionario baseline como
  referencia (acc 0,548 vs W+C+600 0,856).
- **Por qué**: la quantificación honesta que falta; diferencia la página.
- **Entregable**: banner + section de límites con los números.

### Paso 7 — Revisión y cierre
- Verificar `make test` (26 tests) sigue pasando.
- Regenerar `datos_web/` si se añadieron campos (`make web`).
- Actualizar `data/manifest.json` si se añadieron activos.

---

## 4. Fuentes de datos

### 4.1. Archivos locales del repo (rutas seguras)

Todos los datos ya están publicados. **No regenerar ni tocar** los CSV/JSON
de `data/` y `resultados/` salvo que se reconstruya el análisis
(`scripts/analisis_resultados.py`).

**Clasificación y predicciones:**
- `resultados/clasificacion_wc600_9725.csv` — 9.725 filas. Columnas clave:
  `intervencion_id`, `meeting_id`, `prediccion_v3`, `prob_h_no_calibrada`,
  `prob_d_no_calibrada`, `prob_n_no_calibrada`, `score_hd_continuo`,
  `acuerdo_miembros`. **No contiene texto** (evita duplicado).

**Texto del corpus:**
- `data/corpus_bcch_2005_2015.csv` — 9.725 filas. Columnas: `intervencion_id`,
  `meeting_id`, `anio`, `texto`, `cargo`, `actor`. **Es la fuente única del
  texto** (fuente canónica, no modificar).

**Acuerdos y tono por reunión:**
- `resultados/analisis_descriptivo/acuerdo_consejo_por_reunion.csv` — 132
  filas. `meeting_id`, `fecha`, `acuerdo_accion` (subir/bajar/mantener),
  `acuerdo_magnitud_pb_final`, `acuerdo_tpm_objetivo`.
- `resultados/analisis_descriptivo/orientacion_reunion.csv` — 132 filas.
  `meeting_id`, `universo`, `tono_neto_general`, `score_hd_continuo_medio`,
  `fecha`. Filtrar por `universo == 'todas_las_intervenciones'`.

**Tópicos NMF y ejes:**
- `resultados/analisis_descriptivo/asignacion_topicos_modelo_nmf.csv` —
  `intervencion_id`, `topico_modelo_1`, `peso_tema_*`, `entropia_topicos`.
- `resultados/analisis_descriptivo/topicos_modelo_nmf.csv` — `topico_modelo`,
  `nombre_auditado` (14 tópicos).
- `resultados/analisis_descriptivo/evolucion_topicos_modelo_por_reunion.csv` —
  `meeting_id`, `eje_tematico`, `proporcion_seis_ejes` (6 ejes).
- `resultados/analisis_descriptivo/radar_tematico_actores.csv` — perfiles por
  actor, 6 ejes, `muestra_apta_radar`.

**Tabla maestra (única fuente de etiquetas + procedencia):**
- `resultados/analisis_descriptivo/tabla_maestra.csv` — 9.725 filas.
  `intervencion_id`, `etiqueta_analisis`, `relevancia_analisis`, `actor`,
  `tipo_actor`, `meeting_id`, `anio`, `score_hd_continuo`, `procedencia_etiqueta`.

**Votos:**
- `resultados/analisis_descriptivo/base_votos_acta_actor.csv` — 649 filas.
  `meeting_id`, `actor`, `voto_accion_final`, `coincide_final_con_acuerdo`,
  `voto_magnitud_pb_final`, `voto_tpm_objetivo_final`.

**Evaluación y benchmark:**
- `data/resultados_evaluacion_ciega.json` — métricas oficiales (accuracy
  0,8562, macro-F1 0,7463, F1-HD 0,6632) + matriz de confusión.
- `data/benchmark_modelos.json` — 14 modelos comparados.
- `data/evaluacion_ciega_gold.csv` — 300 filas (texto + etiqueta_v3).
- `data/predicciones_evaluacion_ciega.csv` — predicciones del gold +
  `pred_wc_m1..m5` (para calcular desacuerdo del ensamble).

### 4.2. Paquete `datos_web/` (generado, para el frontend)

**Generado por** `scripts/preparar_datos_web.py` (`make web`). **No editar
manualmente**. La convención del frontend: cargar primero `resumen`,
`metodologia`, `series_generales`, `topicos` y `actas/index`; los años se
cargan solo al abrir una reunión.

- `datos_web/resumen.json` — cifras canónicas.
- `datos_web/metodologia.json` — definiciones y advertencias obligatorias.
- `datos_web/series_generales.json` — `orientacion_anual`,
  `orientacion_por_universo`.
- `datos_web/topicos.json` — 14 tópicos auditados + cruce blando H/D/N.
- `datos_web/actores.json` — 61 perfiles (55 personas); radar, tópicos,
  serie anual.
- `datos_web/reuniones.json` — 132 fichas: acuerdo, dispersión, votos.
- `datos_web/actas/index.json` — selector de reuniones.
- `datos_web/actas/20??.json` — intervenciones por año (carga diferida).
- `datos_web/manifest.json` — tamaños y SHA-256 de cada archivo.

> **Si un bloque necesita un campo que no está en `datos_web/`**, la forma
> correcta es: añadir el cálculo a `scripts/preparar_datos_web.py`, regenerar
> con `make web`, y **no** copiar resultados manualmente. Ver
> `docs/PRACTICAS.md` (outputs generados, no editados a mano).

### 4.3. URLs externas (research de referencia)

Para contexto de diseño y justificación de las intuiciones. **No son fuentes
de datos del proyecto** — los datos vienen de los archivos locales arriba.

**Benchmark del Estado del Arte:**
- Trillion Dollar Words (FOMC, 3 clases, sentence splitting) —
  https://arxiv.org/abs/2305.07972 ·
  https://aclanthology.org/2023.acl-long.368.pdf
- Gorodnichenko et al., *The Voice of Monetary Policy* (diccionario, TextSentiment) —
  https://www.bankofengland.co.uk/-/media/boe/files/events/2021/november/advanced-analytics-conference/tho-pham-paper--the-voice-of-monetary-policy.pdf ·
  https://cepr.org/voxeu/columns/voice-monetary-policy
- Colombia BanRep, *Reading Between the Lines* (Word2Vec + BETO + GPT-4o) —
  https://www.banrep.gov.co/en/publications-research/working-papers-economics/reading-between-lines-quantitative
- ECB, *Between hawks and doves* —
  https://www.ecb.europa.eu/pub/pdf/scpwps/ecb.wp2085.en.pdf
- Gambacorta et al., CB-LMs (SUERF) —
  https://www.suerf.org/wp-content/uploads/2024/12/SUERF_Policy_Brief_1054_Gambacorta-et-al.pdf
- NMF → yield curve — https://arxiv.org/abs/1809.08718
- RBI BERTopic — https://arxiv.org/html/2411.04808

**Productos de referencia (patrón de interfaz):**
- Hawkometer (escala -10/+10, shift, rationale, metodología) —
  https://centralbank.watch/hawkometer/ ·
  https://centralbank.watch/hawkometer/methodology/
- MacroMicro Central Bank (índices 0-100, statement vs voter) —
  https://en.macromicro.me/central_bank/overview ·
  https://en.macromicro.me/charts/80611/us-mm-fed-statement-hawkish-dovish-and-optimistic-index
- monetary.live (225k oraciones, boilerplate, doble temperatura) —
  https://dev.to/aufklarer/building-an-nlp-pipeline-to-classify-225000-central-bank-sentences-gaf
- FOMC signal agent (LLM, citas verificadas) —
  https://github.com/YDawoud7/fomc-signal-agent

**Scrollytelling (patrón de diseño):**
- Flourish, scrollytelling examples —
  https://flourish.studio/blog/scrollytelling-examples/
- FT dynamic storytelling case —
  https://belkas.design/case-study-ft-dynamic-storytelling.html

### 4.4. Reproducir los números ya validados

```bash
make cotejo        # reproduce todos los números de FASE3_COTEJO_IDEAS.md
# o: python scripts/cotejo_fase3.py
```

---

## 5. Números ya validados (no recalcular)

Del cotejo (ver `scripts/cotejo_fase3.py` y `docs/FASE3_COTEJO_IDEAS.md`):

| Idea | Resultado |
|---|---|
| **TPM overlay** | corr tono vs magnitud firmada **0,484**; subir +0,127 / bajar -0,139 / mantener +0,002 |
| **Índice -10/+10** | tono -0,214..+0,245 → ×40 = -8,6..+9,8 (encaja -10/+10) |
| **Shift** | giros >0,08 en 2007, 2009 (-0,182), 2014, 2015 (+0,121) |
| **Heatmap** | Inflación H 20,4% D 6,5% tono **+0,139**; pb +0,173; resto ≈ 0 |
| **Incertidumbre** | unánime 0,868 vs desacuerdo 0,583; prob<0,5 = 2,9% (280) |
| **Prevalencia** | precisión H 0,696→**0,416**, D 0,516→**0,347** |
| **Diccionario** | acc 0,548 vs W+C+600 0,856 |
| **Rationale** | 97/132 reuniones con cita prob>0,7 |
| **Consejo vs consejeros** | diff sd 0,17 (ruidoso); dispersión sd 0,256 |
| **Longitud vs error** | Q1 (78-391 chars) acc 0,973 → Q3 (1.913-4.407) 0,733 |

---

## 6. Precauciones y trampas

1. **No mostrar conteos duros como verdad.** "499 hawkish / 360 dovish" son
   predicciones con precisión real ~0,4. Mostrar **score continuo + prob +
   incertidumbre**.
2. **No usar la métrica del gold como métrica de producto.** Es muestra
   enriquecida, no prevalencia. El banner de prevalencia lo explicita.
3. **No rankear al Consejo institucional.** n=2-3 por reunión, ruidoso. Mostrar
   con n/IC, dispersión de consejeros.
4. **Las citas son extracciones literales, no transcripciones.** El corpus es
   **secuencias reconstruidas desde el acta publicada**, nunca transcripción
   estenográfica. No llamar "transcripción" a las intervenciones.
5. **No inferir causalidad, habilidad, influencia o personalidad.** Los índices
   son descriptivos.
6. **Las probabilidades no están calibradas.** Especificar siempre "no
   calibrada" cuando se muestren.
7. **No editar manualmente** `datos_web/` ni los outputs de `resultados/`.
   Regenerar con los scripts y actualizar los `manifest.json`.
8. **No tocar** `data/corpus_bcch_2005_2015.csv` (fuente canónica) ni los
   hashes del `data/manifest.json` salvo regeneración consciente.
9. **`make test` debe seguir pasando** (26 tests) tras cualquier cambio.

---

## 7. Estado del repo

- **Branch actual**: `arena/04754d69-fase-2` (PR abierto: joako0o/FASE_2#8).
- **Código**: scripts en `scripts/`; tests en `tests/test_proyecto_esencial.py`.
- **Convenciones**: PEP 8, docstrings, type hints, rutas relativas
  (`Path(__file__).resolve().parents[1]`), líneas ≤ 99 chars. Ver
  `docs/PRACTICAS.md`.
- **Manifiestos de integridad**: `data/manifest.json` (activos esenciales),
  `resultados/manifest.json`, `modelos/wc600/manifest.json`,
  `datos_web/manifest.json`. Cualquier activo nuevo → actualizar hash.
- **Refactor pendiente (deuda explícita)**: `analisis_resultados.py`
  (1.586 líneas) mantiene docstrings parciales y líneas largas. **No tocarlo
  de paso**: requiere un trabajo propio con tests. No afecta la Fase 3.
