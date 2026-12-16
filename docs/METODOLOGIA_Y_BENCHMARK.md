# Metodología del modelo final

## Objetivo y unidad

Se clasifica cada intervención de las actas del Banco Central de Chile de 2005–2015 según la dirección monetaria doméstica respaldada: hawkish, dovish o neutral. La definición completa está en [CODEBOOK.md](CODEBOOK.md).

<a id="procedencia-de-las-formulas"></a>
## Procedencia de las fórmulas

**Cómo atribuir.** «Biblioteca» identifica software invocado directamente. «Adaptación» indica que se conserva una idea publicada, pero cambian datos, parámetros o reglas. «FASE_2» identifica una convención usada aquí, no una reivindicación de originalidad científica. Citar un antecedente no implica haber copiado su código. El historial local es parcial: `vote` y `log_odds` ya estaban en el límite visible `92986f0`; la comparación por reuniones se incorporó en `97bf8f3`. No se puede certificar la autoría previa de cada línea a partir de esas fechas.

**Alcance de la verificación.** Se inspeccionaron los scripts, los cinco modelos guardados, el código instalado de scikit-learn 1.9.1 y las implementaciones enlazadas de tidylo y Gensim. Estas dos últimas son contrastes independientes, no dependencias ni fuentes probadas del código. Los trabajos originales citados son antecedentes bibliográficos; no se cotejaron todos sus textos íntegros. No se afirma réplica literal ni se atribuyen a los autores las decisiones locales.

### Clasificación y evaluación

- **Biblioteca:** [TfidfVectorizer](https://scikit-learn.org/1.9/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) y `FeatureUnion`. Los dos bloques se normalizan por separado; multiplicar caracteres por 0,5 después de L2 cambia su influencia bajo regularización. No equivale a asignarles el 50 % de la probabilidad. En B el IDF se estima solo con entrenamiento relevante.
- **Biblioteca:** [`_logistic.py`](https://github.com/scikit-learn/scikit-learn/blob/1.9.1/sklearn/linear_model/_logistic.py) y [`_linear_loss.py`](https://github.com/scikit-learn/scikit-learn/blob/1.9.1/sklearn/linear_model/_linear_loss.py). Para los diez ajustes `lbfgs` guardados, la pérdida media ponderada lleva penalización `||β||²/(2 C Σw)`; multiplicar todo por `Σw` da la forma del README. En B se suman los cuadrados de los coeficientes de todas las clases. `C=2`, balanceo y n-gramas son elecciones locales.
- **FASE_2:** la mezcla A/B aplica probabilidad total **suponiendo** que una intervención irrelevante se codifica N. No implica que irrelevancia sea neutralidad económica. Se multiplican las salidas dentro de cada miembro antes de promediar; no se multiplican las medias. La etiqueta dura se obtiene por pluralidad con desempate H, D, N; no es el máximo de la mezcla. El score continuo equivale a la esperanza del código +1/−1/0 bajo esos pesos, no a puntos base ni probabilidades calibradas.
- **Adaptación:** F1 por clase y macro-F1 siguen la [definición estándar](https://scikit-learn.org/1.9/modules/generated/sklearn.metrics.f1_score.html). `F1_HD` promedia solo H y D, pero conserva errores contra N. No es un clasificador binario reevaluado tras retirar neutrales. El bootstrap por reunión descrito en el README corresponde a la evaluación histórica, no a intervalos nuevos para los perfiles. `verificar` comprueba archivos, no repite ese experimento.

### Léxico: qué cambia respecto del método publicado

**Adaptación de** Monroe, Colaresi y Quinn (2008), [Fightin’ Words](https://doi.org/10.1093/pan/mpn018). Se usa diferencia de log-odds con pseudoconteos y varianza aproximada por los recíprocos de los dos conteos aumentados. El contraste es actor frente a resto, no actor frente a un corpus independiente.

En [tidylo, `bind_log_odds.R`](https://github.com/juliasilge/tidylo/blob/5b8d9b0dc9edf48873c6db379e62566905e75f5d/R/bind_log_odds.R#L99-L166), el prior empírico predeterminado usa conteos globales. **Aquí no:** se añade uno a cada conteo conjunto y se reescala el vector a masa total 1.000. Si A=(3,1) y B=(1,1), los pseudoconteos son (625,375), no (4,2). La masa fija regula la contracción de términos raros; no se ha demostrado óptima ni invariante al tamaño del corpus.

El vocabulario se define antes del filtro de tópicos humanos; el prior y los totales se calculan después. Los n-gramas de 1 a 4 palabras se solapan y las intervenciones están agrupadas. El `z_score` sirve para ordenar expresiones, **no** para declarar significación, independencia o autoría exclusiva. Se filtran nombres y términos funcionales tras preseleccionar 300 candidatos por actor. No se verificó estabilidad ante otras masas del prior.

### Temas y radar

- **Biblioteca y adaptación:** [Lee y Seung (1999)](https://doi.org/10.1038/44565) son un antecedente de NMF. Se usa [NMF de scikit-learn](https://scikit-learn.org/1.9/modules/generated/sklearn.decomposition.NMF.html), descenso por coordenadas, pérdida de Frobenius y regularización L2 de ambos factores (`alpha_W=alpha_H=0,00005`, escalados por número de características y muestras respectivamente). No se reproducen las actualizaciones multiplicativas clásicas. Ajustar sobre oraciones de al menos 80 caracteres, elegir K=14 y proyectar intervenciones son decisiones del proyecto. Normalizar los pesos no los convierte en probabilidades posteriores; el resultado depende de la escala de los componentes.
- **Adaptación:** Bouma (2009), *Normalized (Pointwise) Mutual Information in Collocation Extraction*. Para presencia conjunta positiva se usa `log(pxy/(px·py))/−log(pxy)`. Se promedian los 45 pares no ordenados de los diez términos principales por componente, con presencia binaria en la unidad completa, no ventanas móviles. Si no coocurren se asigna −1, límite con marginales positivos fijos. `max_df=0,5` excluye `pxy=1`. [Gensim](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/topic_coherence/direct_confirmation_measure.py#L128-L205) añade epsilon: no se deben comparar resultados como si fueran el mismo estimador. La coocurrencia de un bigrama con una palabra que contiene puede elevar la coherencia por construcción.
- **FASE_2:** diversidad = términos distintos entre `10K` posiciones; redundancia = coseno medio entre componentes diferentes. La estabilidad alinea componentes por coseno mediante [asignación lineal de SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html) y promedia dos comparaciones con el ajuste base. Cambian semilla **e inicialización** (`nndsvda` frente a `nndsvdar`), no la muestra. No mide validez humana ni estabilidad temporal.
- **Adaptación:** [Shannon (1948)](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x), entropía de la mezcla dividida por `log(K)`; el logaritmo usa `1e-15` como resguardo numérico. Un solo peso positivo da 0; sin masa queda ausente. No es incertidumbre del clasificador. `exp(H)` de prevalencias renormalizadas es otra medida: número efectivo de temas, análogo a [Hill (1973), orden 1](https://doi.org/10.2307/1934352), no la exponencial de la entropía normalizada de cada fila.
- **FASE_2:** el radar renormaliza medias sobre seis ejes seleccionados; no promedia porcentajes renormalizados por documento. Base 100 divide por la participación del eje en el corpus. El «percentil» es `100·(rango medio−1)/(n−1)` en el grupo elegible, no la función de distribución empírica. Con nueve personas, un puesto sin empate equivale a 12,5 puntos; no es una escala de habilidad.

### Comparaciones institucionales

**FASE_2:** el tono es la media del código de etiquetas, no del score. Si hay direccionales, tono = cobertura × balance. Sin ellos el tono es cero y el balance indefinido. Los umbrales 10 direccionales, 20 intervenciones sustantivas y 100 intervenciones para elegibilidad son operativos, no umbrales de significación.

El centrado por reunión excluye al propio consejero. Con `m>1` participantes equivale a `m/(m−1)` veces la desviación de la media que lo incluye. No es idéntico a restar efectos fijos de reunión, y la escala cambia si cambia `m`. Las diferencias por pares usan scores sin centrar de reuniones comunes; no constituyen un ranking transitivo. La extracción de votos, la prioridad de imputación y la clasificación de cargos son reglas institucionales del proyecto, no procedimientos validados por las referencias estadísticas anteriores.

## Arquitectura W+C+600

El sistema usa dos etapas:

1. **A — relevancia:** contenido monetario/contextual evaluable frente a irrelevante;
2. **B — postura:** hawkish, dovish o neutral entre casos relevantes.

Si A predice irrelevante, la salida final es neutral. Cada etapa combina TF-IDF de palabras y caracteres y usa regresión logística.

### Parámetros exactos

| Componente | Parámetros |
|---|---|
| Palabras A | n-gramas 1–1; `min_df=3`; `max_df=0.9`; `sublinear_tf=True`; minúsculas; acentos Unicode |
| Palabras B | n-gramas 1–4; resto igual a A |
| Caracteres | `char_wb`; n-gramas 3–5; `min_df=3`; `max_df=0.98`; `sublinear_tf=True`; `max_features=120000` |
| Regresión logística | `class_weight=balanced`; `C=2.0`; `max_iter=2000`; semilla 20260915 |
| Peso de caracteres | miembros 1–5: `1.0, 0.5, 1.0, 1.0, 1.0` |
| Agregación | voto por pluralidad; desempate fijo H, D, N |

## Entrenamiento final

`data/entrenamiento_wc600.csv` contiene 1.596 intervenciones únicas ya excluidas de las 33 reuniones de evaluación y purgadas contra sus textos. La columna `miembros` determina exactamente qué filas recibe cada uno de los cinco modelos:

| Miembro | Filas |
|---:|---:|
| 1 | 1.494 |
| 2 | 1.450 |
| 3 | 1.453 |
| 4 | 1.473 |
| 5 | 1.466 |

Los orígenes únicos disponibles son 1.092 referencias base v3, 67 de la ampliación IA89 y 437 de las dos tandas adicionales tras la cuarentena. Las referencias adicionales fueron asistidas por IA y validadas por personas.

## Prevención de contaminación

- folds agrupados por reunión;
- ninguna reunión ciega entra al entrenamiento final;
- purga de texto normalizado entre entrenamiento y evaluación;
- las citas, fundamentos, confianza, estratos y metadatos de adjudicación no son predictores;
- el test ciego quedó cerrado tras una apertura y no puede usarse para ajustar nuevas variantes.

## Por qué se retuvo TF-IDF

- mejor desempeño controlado que BETO y MrBERT-es en desarrollo;
- mejora confirmada frente a C+89 en evaluación agrupada;
- eficiencia con pocos datos direccionales;
- trazabilidad de vocabulario y coeficientes;
- ejecución reproducible en CPU;
- menor costo y dependencia externa que un encoder remoto.

Esto no demuestra que todos los transformers sean inferiores. El benchmark completo y sus decisiones negativas están en `BENCHMARK_MODELOS.md` y `data/benchmark_modelos.json`.

## Artefactos guardados

Los cinco miembros ajustados se conservan en `modelos/wc600/` con hashes y versiones. La clasificación completa incluye probabilidades no calibradas H/D/N y `score_hd_continuo = P(H)-P(D)`. Estas probabilidades sirven para agregación descriptiva, no deben presentarse como probabilidades calibradas.

No se guardó una tabla explotada de tokens: el vocabulario, IDF y modelos persistidos contienen la representación necesaria, y las frecuencias/n-gramas agregados están en `resultados/analisis_descriptivo/`. Tampoco se generaron embeddings densos, porque no intervienen en W+C+600; quedan reservados para una hipótesis temática posterior.
