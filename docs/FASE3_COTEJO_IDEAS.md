# Fase 3 — Cotejo de ideas (página web de resultados)

> **Objetivo:** antes de construir la página, probar contra los datos reales de FASE_2 las 12 ideas que salieron del research de trabajos top (FOMC, ECB, Colombia, Hawkometer, MacroMicro, monetary.live, scrollytelling).
> **Método:** cada idea se prueba con un cálculo reproducible. No es opinión: es número.
> **Reproducir:** `python scripts/cotejo_fase3.py` (solo stdlib, ~1s).

---

## 1. Lista de ideas cotejadas

| # | Idea | Origen |
|---|---|---|
| 1 | Índice -10/+10 + indicador de giro (shift 30d vs 60d) | Hawkometer (centralbank.watch) |
| 2 | Overlay tono vs TPM decidida (validación externa) | Colombia BanRep 2025, ECB HD vs MRO, Shah et al. |
| 3 | Rationale por reunión: 2-3 citas literales que más empujaron H/D | Hawkometer, LLM FOMC agent (citas verificadas) |
| 4 | Heatmap stance × tema (qué tema es hawkish/dovish) | monetary.live (225k oraciones), RBI BERTopic |
| 5 | Consejo vs consejeros ponderado por votante + dispersión | Hawkometer, MacroMicro Statement vs Voter |
| 6 | Filtro/explicación de boilerplate (frases fórmula) | monetary.live ("boilerplate is the enemy") |
| 7 | Sentence splitting (oración vs intervención completa) | Shah et al. (but/however), Gorodnichenko |
| 8 | Diccionario Gorodnichenko-style como baseline | Gorodnichenko et al. 2021 |
| 9 | BERTopic (embeddings) en vez de NMF | RBI 2024, Fed BERTopic |
| 10 | Índice de optimismo inverso al hawkish | MacroMicro (Hawk-Dove vs Optimism) |
| 11 | Flag de incertidumbre: desacuerdo de miembros + prob<0,5 | Hawkometer (limitaciones), monetary.live (doble temp) |
| 12 | Corrección por prevalencia natural (gold enriquecido ≠ corpus) | Shah et al., Colombia (challenge vs prevalencia) |

---

## 2. Scorecard — veredicto en una tabla

| # | Idea | Resultado clave (probado) | Valor | Esfuerzo | Veredicto |
|---|---|---|---|---|---|
| 2 | TPM overlay | corr tono vs magnitud firmada **0,484**; subir +0,127 / bajar −0,139 / mantener +0,002 | **Muy alto** | Bajo | ✅ **HACER — gráfico hero** |
| 1 | -10/+10 + shift | tono −0,214..+0,245 → ×40 = −8,6..+9,8; shift detecta 2009 (−0,18) y 2015 (+0,12) | **Alto** | Bajo | ✅ **HACER** |
| 12 | Prevalencia natural | precisión H 0,696→**0,416**, D 0,516→**0,347** en prevalencia real | **Muy alto** | Bajo | ✅ **HACER — banner obligatorio** |
| 4 | Heatmap stance×tema | solo inflación (+0,139) y pb (+0,173) son direccionales; resto ≈0 | **Alto** | Bajo | ✅ **HACER (6 ejes, no 14)** |
| 11 | Incertidumbre visible | unánime 0,868 vs desacuerdo 0,583; prob<0,5 = 2,9% (280) | **Alto** | Bajo | ✅ **HACER (opacidad/icono)** |
| 3 | Citas rationale | 97/132 reuniones tienen cita prob>0,7; textos largos 5-7k chars | **Alto** | Medio | ✅ **HACER con snippet inteligente** |
| 5 | Consejo vs consejeros | diff media +0,005 sd 0,17 (ruidoso, Consejo n=2-3); voto vs etiqueta 71,8% | Medio-Alto | Medio | ⚠️ **HACER versión simple** |
| 10 | Optimismo (actividad) | corr actividad vs tono **−0,286** (inverso, como MacroMicro) | Medio | Bajo | ⚠️ **Opcional** |
| 6 | Boilerplate | mantener 13,3%, "tasa de política monetaria" 11,5%, presentación 11,2% | Medio | Bajo | ⚠️ **Solo metodología** |
| 7 | Sentence splitting | 38,1% con conector contrastivo; Q1 acc 0,973 vs Q3 0,733 (longitud→error) | Alto (modelo) | Alto | ❌ **No ahora; documentar** |
| 8 | Diccionario | acc **0,548** vs W+C+600 0,856; F1-D ~0,1 | Bajo | Bajo | ❌ **No como modelo; sí baseline** |
| 9 | BERTopic | entropía NMF 0,575, peso top1 0,444; requiere embeddings+UMAP/HDBSCAN | Incierto | Alto | ❌ **No ahora (Fase 4)** |

**Resumen:** 6 ideas con valor alto/muy alto y esfuerzo bajo-medio. Esas 6 son la página. El resto es metodología o Fase 4.

---

## 3. Detalle por idea (con números)

### Idea 2 — TPM overlay ⭐ HALLAZGO DE ALTO VALOR
- 132 reuniones: subir 35, bajar 17, mantener 80.
- Tono medio: **subir +0,127 · bajar −0,139 · mantener +0,002**. Separación casi perfecta.
- Correlación tono vs magnitud firmada (subir +, bajar −, mantener 0): **0,484**. Score continuo: 0,446.
- Lag: tono_t vs mag_{t+1} = 0,437 (no hay lead fuerte; es contemporáneo, como en Colombia/ECB).
- **Conclusión:** tu índice *sí* coincide con la decisión real. Es la validación externa que te faltaba y es tu gráfico hero. Sin esto, la página es taxonomía; con esto, es medición.

### Idea 1 — Hawkometer -10/+10 + shift ⭐
- Tono por reunión: min −0,214, max +0,245. ×40 → −8,6..+9,8. **Encaja perfecto en -10/+10** sin forzar.
- Shift 3 vs 6 reuniones (adaptación mensual de 30d vs 60d) detecta giros reales:
  - 2009-02/03: −0,157 / −0,182 (giro dovish crisis)
  - 2014-01: −0,114 (dovish fuerte)
  - 2015-04: +0,121 (giro hawkish 2015, subir oct/dic)
- **Conclusión:** unifica tus 3 métricas (tono/balance/cobertura) en **un índice + un shift**. Mucho más legible.

### Idea 12 — Prevalencia natural ⭐ HALLAZGO CRÍTICO
- Gold enriquecido: H 14,7% D 7,0%. Corpus real (tabla maestra): H 5,1% D 3,7% N 91,2%.
- Aplicando la matriz de confusión del gold a prevalencia natural:
  - Precisión H: 0,696 → **0,416**
  - Precisión D: 0,516 → **0,347**
- Es decir, **~58% de los H predichos y ~65% de los D predichos serían falsos** si la prevalencia real es la del corpus.
- **Conclusión:** no puedes mostrar conteos duros ("499 hawkish") como verdad. Tienes que mostrar **score continuo + prob + incertidumbre**, y un banner: "gold enriquecido, precisión real menor". Esto es honestidad y te diferencia de MacroMicro/Hawkometer.

### Idea 4 — Heatmap stance × tema ⭐
NMF principal vs etiqueta (9.724 intervenciones):
- **Inflación (09): H 20,4% D 6,5% tono +0,139** ← único eje económico direccional
- Magnitudes pb (14): H 34,3% D 17,0% tono +0,173 ← circular (es decisión), excluido del radar con razón
- Decisión TPM (05): H 13,8% D 11,0% tono +0,028
- Actividad (01): −0,011 · Laboral (02): −0,002 · Commodities (03): +0,008 · Externo (08/13): −0,007/+0,009 · Tipo de cambio (10): 0,000 · Tasas (12): +0,014
- Humano: `decision_tpm` H 25,1% D 13,2% tono +0,119; `acuerdo_comunicado` H 15,3% D 12,5%.

**Conclusión:** el heatmap cuenta una historia clara: **"solo cuando hablan de inflación (y de pb) la postura se vuelve direccional; el resto del diagnóstico es neutral"**. Eso es publicable. Usa los **6 ejes**, no los 14.

### Idea 11 — Incertidumbre visible
- Gold: unánime **0,868** (249/287) vs desacuerdo **0,583** (7/12, n chico pero consistente con docs).
- Corpus: prob max <0,5 en **280 (2,9%)**, de ellos 128 con desacuerdo de miembros.
- **Conclusión:** desacuerdo y baja prob *sí* predicen error. En la web: opacidad por prob, icono ⚠, y filtro "solo alta confianza". Costo casi cero (ya tienes `acuerdo_miembros` y `prob_*`).

### Idea 3 — Citas rationale
- 97/132 reuniones tienen al menos una intervención con prob H o D >0,7. Factible.
- Problema: textos de 5-7k chars, primeros 280 chars son boilerplate ("El señor Gerente señala que…"). Hay que extraer la **oración con keyword TPM** (subir/bajar/mantener/inflación), no el inicio.
- **Conclusión:** hacer, pero con snippet inteligente (oración + actor + prob). Es lo que más genera confianza (Hawkometer muestra rationale + frases clave).

### Idea 5 — Consejo vs consejeros
- Diff Consejo − consejeros: media +0,005, sd 0,17, |diff|>0,1 en 81/132. **Ruidoso** porque Consejo institucional tiene n=2-3 por reunión vs consejeros n=13-24.
- Dispersión de consejeros (score continuo): spread medio 0,256, max 0,875. Hay dispersión real que mostrar.
- Voto final vs etiqueta de la *misma* intervención: **71,8%** (402 vs 158). Gap de 28% entre "qué votó" (regex) y "qué postura expresó" (modelo). Interesante, pero no mezclar sin explicar.
- **Conclusión:** versión simple: línea Consejo + banda de dispersión de consejeros, siempre con n visible. No ponderación compleja por votante (no tienes lista oficial de votantes por reunión en datos limpios).

### Idea 10 — Optimismo
- Corr actividad vs tono: **−0,286** (inverso, como MacroMicro: dovish = optimista). Inflación +0,166, tipo de cambio +0,154.
- **Conclusión:** funciona como segunda línea ("actividad alta ↔ tono dovish"), pero es correlación moderada. Opcional, con cautela ("proxy, no optimismo medido").

### Idea 6 — Boilerplate
- "mantener/mantención" 13,3% · "tasa de política monetaria" 11,5% · "presentación" 11,2% · "siendo las" 3,0%.
- Confirma que hay fórmula institucional, pero no domina. Útil para explicar "neutral difícil" (acc 0,759 en gold), no para un filtro nuevo.

### Idea 7 — Sentence splitting
- 38,1% de intervenciones tienen conector contrastivo (pero/sin embargo/aunque…).
- Longitud → error: Q1 (78-391 chars) acc **0,973** · Q2 0,880 · Q3 **0,733** · Q4 0,840. Errores mediana 3.405 chars vs aciertos 1.648.
- **Conclusión:** la intervención larga diluye la señal (Shah et al. ya lo vieron). Para la web: flag de longitud en explorador. Para el modelo: Fase 4, no ahora.

### Idea 8 — Diccionario
- Baseline Gorodnichenko-style simplificado en español: **acc 0,548**, precisión H 0,22 D 0,10. Muy lejos de W+C+600 (0,856).
- **Conclusión:** en español e intervención completa, el diccionario no sirve. Justifica tu ML supervisado. Ponlo en metodología como baseline, no como producto.

### Idea 9 — BERTopic
- NMF: entropía media 0,575, peso top1 0,444 (tópicos mezclados, como en literatura).
- BERTopic exige embeddings (SentenceTransformer) + UMAP + HDBSCAN, no está en `requirements.txt`, descarga modelos. Esfuerzo alto, ganancia incierta para la web (tus 14 nombres ya están auditados).
- **Conclusión:** no ahora.

---

## 4. Los 3 hallazgos de alto valor

1. **Tu índice ya valida contra la TPM (corr 0,48).** Es tu titular. Ningún dashboard comercial muestra esto con tus datos.
2. **Solo la inflación mueve la postura.** El heatmap lo prueba. Es una frase para el hero.
3. **La precisión real es mucho menor que la del gold (0,42/0,35).** Si lo muestras con incertidumbre (score continuo, prob, desacuerdo), tu página es *más* creíble que Hawkometer/MacroMicro, no menos.

---

## 5. Propuesta priorizada para la página (Fase 3)

**Tier 1 — Hacer ya (6 ideas, esfuerzo bajo-medio):**
1. Índice -10/+10 por reunión + TPM overlay + shift (Ideas 1+2)
2. Heatmap 6 ejes × H/D/N (Idea 4)
3. Explorador de reunión con 2 citas rationale + prob + desacuerdo (Ideas 3+11)
4. Banner de prevalencia + score continuo (Idea 12)
5. Consejo vs dispersión consejeros con n visible (Idea 5 simple)

**Tier 2 — Opcional:**
6. Línea actividad como "optimismo proxy" (Idea 10)
7. Página metodología con boilerplate + diccionario baseline (Ideas 6+8)

**Tier 3 — No hacer en Fase 3:**
- Reentrenar a oración, BERTopic, LLM (Ideas 7+9). Dejar como Fase 4 documentada.

**Estructura scrolly sugerida (una idea por scroll):**
1. Hero: índice -10/+10 + TPM (Idea 2)
2. ¿Qué significa hawkish? 3 citas (Idea 3)
3. Solo la inflación mueve la postura: heatmap (Idea 4)
4. Quién habla: Consejo vs consejeros + dispersión (Idea 5)
5. Explorador: 132 reuniones, citas, incertidumbre (Ideas 3+11)
6. Metodología y límites (Ideas 6+8+12)

---

## 6. Referencias (research previo)

- Shah et al., *Trillion Dollar Words*, ACL 2023 — https://arxiv.org/abs/2305.07972
- Gorodnichenko et al., *The Voice of Monetary Policy* — https://www.bankofengland.co.uk/-/media/boe/files/events/2021/november/advanced-analytics-conference/tho-pham-paper--the-voice-of-monetary-policy.pdf
- BanRep Colombia, *Reading Between the Lines* — https://www.banrep.gov.co/en/publications-research/working-papers-economics/reading-between-lines-quantitative
- ECB WP 2085, *Between hawks and doves* — https://www.ecb.europa.eu/pub/pdf/scpwps/ecb.wp2085.en.pdf
- Gambacorta et al., CB-LMs, SUERF 2024 — https://www.suerf.org/wp-content/uploads/2024/12/SUERF_Policy_Brief_1054_Gambacorta-et-al.pdf
- Hawkometer — https://centralbank.watch/hawkometer/ · Metodología — https://centralbank.watch/hawkometer/methodology/
- MacroMicro Central Bank — https://en.macromicro.me/central_bank/overview
- monetary.live pipeline (225k oraciones) — https://dev.to/aufklarer/building-an-nlp-pipeline-to-classify-225000-central-bank-sentences-gaf
- NMF yield curve — https://arxiv.org/abs/1809.08718 · RBI BERTopic — https://arxiv.org/html/2411.04808
- Scrollytelling (Flourish) — https://flourish.studio/blog/scrollytelling-examples/ · FT case — https://belkas.design/case-study-ft-dynamic-storytelling.html
