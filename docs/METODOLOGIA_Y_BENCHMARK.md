# Metodología del modelo final

## Objetivo y unidad

Se clasifica cada intervención de las actas del Banco Central de Chile de 2005–2015 según la dirección monetaria doméstica respaldada: hawkish, dovish o neutral. La definición completa está en [CODEBOOK.md](CODEBOOK.md).

<a id="procedencia-de-las-formulas"></a>
## Procedencia de las fórmulas

**Cómo atribuir.** «Biblioteca» identifica software invocado directamente. «Adaptación» indica que se conserva una idea publicada, pero cambian datos, parámetros o reglas. «FASE_2» identifica una convención usada aquí, no una reivindicación de originalidad científica. Citar un antecedente no implica haber copiado su código. El historial local es parcial: `vote` y `log_odds` ya estaban en el límite visible `92986f0`; la comparación por reuniones se incorporó en `97bf8f3`. No se puede certificar la autoría previa de cada línea a partir de esas fechas.

**Alcance de la verificación.** Se inspeccionaron los scripts, los cinco modelos guardados, el código instalado de scikit-learn 1.9.1 y las implementaciones enlazadas de tidylo y Gensim. Estas dos últimas son contrastes independientes, no dependencias ni fuentes probadas del código. Los trabajos originales citados son antecedentes bibliográficos; no se cotejaron todos sus textos íntegros. No se afirma réplica literal ni se atribuyen a los autores las decisiones locales.

### Por qué se conservan estas medidas

**Tono monetario: antecedente verificado en código.** Shah, Paturi y Chava (2023), *Trillion Dollar Words: A New Financial Dataset, Task & Market Analysis*, calculan `(H−D)/total` en [la función publicada con el trabajo, líneas 22–41](https://github.com/gtfintechlab/fomc-hawkish-dovish/blob/98646987452b326507479cf641571b33814bb73f/code_market_analysis/aggregate_measure.py#L22-L41). Coincide el cociente para grupos no vacíos, no el diseño completo. Allí se cuentan oraciones clasificadas del FOMC. Aquí se cuentan intervenciones del BCCh, con etiquetas de distinta procedencia, manteniendo actor y turno. Un fragmento largo no recibe más peso por tener más oraciones. A cambio, dividir un turno puede cambiar el índice. Por ejemplo, un turno H con tres oraciones H y otro D con una D darían 0 por intervención y +0,5 por oración. No se atribuye al artículo el filtro de relevancia ni la validación del corpus chileno.

**Qué indicador responde a qué pregunta.** Para describir todo el registro analizable se usa el tono completo. Para estudiar el contenido clasificado como relevante se restringe el denominador; el resultado depende también de errores de relevancia. Para comparar solo posiciones direccionales se informa balance junto con cobertura, recuentos y reuniones. Un H y 99 N producen balance +1 pero tono y cobertura de 0,01. La descomposición hace visible el efecto de los neutrales y evita elegir el denominador que da la cifra más intensa. Estas medidas tratan H y D simétricamente, no estiman el tamaño en puntos base de una preferencia.

**Elección del estimador individual.** Para contrastar A y B se prefiere la diferencia media en reuniones comunes a la diferencia de sus medias históricas. Si ambos scores contienen un mismo término aditivo de reunión, este se cancela al restarlos. Dar igual peso a cada reunión evita que domine aquella con más fragmentos. No elimina selección de asistentes, roles, asuntos tratados ni shocks que afecten de manera distinta a cada participante. Sin solapamiento no se extrapola. El centrado contra compañeros responde a otra pregunta: posición respecto del grupo presente, no efecto individual permanente.

**Por qué no sustituir automáticamente por la versión histórica.** En NMF el objetivo es obtener ejes no negativos descriptivos, no replicar un optimizador. Regularizar ambos factores limita su crecimiento y penaliza escalas extremas, pero no identifica una solución única. Cambiar de solver exige volver a alinear componentes, auditar ejemplos y reconstruir radares. Para NPMI la presencia binaria evita multiplicar la contribución de una unidad por repeticiones internas; el límite −1 conserva los pares ausentes en lugar de promediar solo asociaciones observadas. Ninguna de estas elecciones demuestra superioridad frente a otras variantes. Se mantienen para comparar dentro del corpus, no para equiparar puntuaciones de implementaciones distintas.

### Clasificación y evaluación

- **Biblioteca:** [TfidfVectorizer](https://scikit-learn.org/1.9/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) y `FeatureUnion`. Los dos bloques se normalizan por separado; multiplicar caracteres por 0,5 después de L2 cambia su influencia bajo regularización. No equivale a asignarles el 50 % de la probabilidad. En B el IDF se estima solo con entrenamiento relevante.
- **Biblioteca:** [`_logistic.py`](https://github.com/scikit-learn/scikit-learn/blob/1.9.1/sklearn/linear_model/_logistic.py) y [`_linear_loss.py`](https://github.com/scikit-learn/scikit-learn/blob/1.9.1/sklearn/linear_model/_linear_loss.py). Para los diez ajustes `lbfgs` guardados, la pérdida media ponderada lleva penalización `||β||²/(2 C Σw)`; multiplicar todo por `Σw` da la forma del README. En B se suman los cuadrados de los coeficientes de todas las clases. `C=2`, balanceo y n-gramas son elecciones locales.
- **FASE_2:** la mezcla A/B aplica probabilidad total **suponiendo** que una intervención irrelevante se codifica N. No implica que irrelevancia sea neutralidad económica. Se multiplican las salidas dentro de cada miembro antes de promediar; no se multiplican las medias. La etiqueta dura se obtiene por pluralidad con desempate H, D, N; no es el máximo de la mezcla. El score continuo equivale a la esperanza del código +1/−1/0 bajo esos pesos, no a puntos base ni probabilidades calibradas.
- **Adaptación:** F1 por clase y macro-F1 siguen la [definición estándar](https://scikit-learn.org/1.9/modules/generated/sklearn.metrics.f1_score.html). `F1_HD` promedia solo H y D, pero conserva errores contra N. No es un clasificador binario reevaluado tras retirar neutrales. El bootstrap por reunión descrito en el README corresponde a la evaluación histórica, no a intervalos nuevos para los perfiles. `verificar` comprueba archivos, no repite ese experimento.

### Léxico: qué cambia respecto del método publicado

**Adaptación de** Monroe, Colaresi y Quinn (2008), [Fightin’ Words](https://doi.org/10.1093/pan/mpn018). Se usa diferencia de log-odds con pseudoconteos y varianza aproximada por los recíprocos de los dos conteos aumentados. El contraste es actor frente a resto, no actor frente a un corpus independiente.

En [tidylo, `bind_log_odds.R`](https://github.com/juliasilge/tidylo/blob/5b8d9b0dc9edf48873c6db379e62566905e75f5d/R/bind_log_odds.R#L99-L166), el prior empírico predeterminado usa conteos globales. **Aquí no:** se añade uno a cada conteo conjunto y se reescala el vector a masa total 1.000. Si A=(3,1) y B=(1,1), los pseudoconteos son (625,375), no (4,2). La masa fija regula la contracción de términos raros; no se ha demostrado óptima ni invariante al tamaño del corpus.

El vocabulario se define antes del filtro de tópicos humanos; el prior y los totales se calculan después. Los n-gramas de 1 a 4 palabras se solapan y las intervenciones están agrupadas. El `z_score` sirve para ordenar expresiones, **no** para declarar significación, independencia o autoría exclusiva. Se filtran nombres y términos funcionales tras preseleccionar 300 candidatos por actor.

**Justificación y contraste del prior.** Una masa fija evita que la fuerza total del prior crezca automáticamente al ampliar el corpus. La proporción posterior de un término en A es una media ponderada de su frecuencia relativa observada y la frecuencia de fondo suavizada, con peso del prior `α₀/(n_A+α₀)`. Por eso se regularizan más los grupos pequeños. El +1 evita pseudoconteos nulos. Esto justifica la familia, no el valor exacto 1.000: se conserva como especificación previa, sin elegirlo retrospectivamente por los resultados.

Se recalcularon las listas manteniendo fijos corpus, vocabulario, contraste actor–resto, varianza aproximada, filtros y tamaño de lista. Se compararon los 20 primeros términos de cada una de 27 personas con la lista inicial. `export_vocabulary` genera tres indicadores por fila de `vocabulario_distintivo_por_actor.csv`:

| Alternativa | Campo de pertenencia al top 20 alternativo | Pares actor–término conservados de 540 | Mínimo / mediana / máximo por persona |
|---|---|---:|---:|
| Masa 100, mismo suavizado | `top20_masa_100` | 540 (100 %) | 20 / 20 / 20 |
| Masa 10.000, mismo suavizado | `top20_masa_10000` | 527 (97,6 %) | 17 / 20 / 20 |
| Pseudoconteos A+B sin reescalar | `top20_prior_empirico` | 330 (61,1 %) | 1 / 13 / 18 |

La última alternativa toma de tidylo solo la construcción del prior. Excluye características sin conteos después del filtro y mantiene el contraste contra el resto, no las odds globales de tidylo. Cambian masa y suavizado simultáneamente. No es una reproducción completa del paquete ni una prueba del método original de Monroe et al. Se mide pertenencia, no orden, y los resultados no prueban estabilidad ante otras muestras. Solo 330 pares permanecen en las tres alternativas. Para ejemplos menos dependientes del prior se recomienda exigir los tres indicadores verdaderos y revisar el contexto; incluso una frase estable puede reflejar protocolo institucional, no posición monetaria.


### Temas y radar

- **Biblioteca y adaptación:** [Lee y Seung (1999)](https://doi.org/10.1038/44565) son un antecedente de NMF. Se usa [NMF de scikit-learn](https://scikit-learn.org/1.9/modules/generated/sklearn.decomposition.NMF.html), descenso por coordenadas, pérdida de Frobenius y regularización L2 de ambos factores (`alpha_W=alpha_H=0,00005`, escalados por número de características y muestras respectivamente). No se reproducen las actualizaciones multiplicativas clásicas. Ajustar sobre oraciones de al menos 80 caracteres, elegir K=14 y proyectar intervenciones son decisiones del proyecto. Normalizar los pesos no los convierte en probabilidades posteriores; el resultado depende de la escala de los componentes.
- **Adaptación:** Bouma (2009), *Normalized (Pointwise) Mutual Information in Collocation Extraction*. Para presencia conjunta positiva se usa `log(pxy/(px·py))/−log(pxy)`. Se promedian los 45 pares no ordenados de los diez términos principales por componente, con presencia binaria en la unidad completa, no ventanas móviles. Si no coocurren se asigna −1, límite con marginales positivos fijos. `max_df=0,5` excluye `pxy=1`. [Gensim](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/topic_coherence/direct_confirmation_measure.py#L128-L205) añade epsilon: no se deben comparar resultados como si fueran el mismo estimador. La coocurrencia de un bigrama con una palabra que contiene puede elevar la coherencia por construcción.
- **FASE_2:** diversidad = términos distintos entre `10K` posiciones; redundancia = coseno medio entre componentes diferentes. La estabilidad alinea componentes por coseno mediante [asignación lineal de SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html) y promedia dos comparaciones con el ajuste base. Cambian semilla **e inicialización** (`nndsvda` frente a `nndsvdar`), no la muestra. No mide validez humana ni estabilidad temporal.
- **Adaptación:** [Shannon (1948)](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x), entropía de la mezcla dividida por `log(K)`; el logaritmo usa `1e-15` como resguardo numérico. Un solo peso positivo da 0; sin masa queda ausente. No es incertidumbre del clasificador. `exp(H)` de prevalencias renormalizadas es otra medida: número efectivo de temas, análogo a [Hill (1973), orden 1](https://doi.org/10.2307/1934352), no la exponencial de la entropía normalizada de cada fila.
- **FASE_2:** el radar renormaliza medias sobre seis ejes seleccionados; no promedia porcentajes renormalizados por documento. Base 100 divide por la participación del eje en el corpus. El «percentil» es `100·(rango medio−1)/(n−1)` en el grupo elegible, no la función de distribución empírica. Con nueve personas, un puesto sin empate equivale a 12,5 puntos; no es una escala de habilidad.

### Comparaciones institucionales

**Adaptación y convenciones locales:** el tono es la media del código de etiquetas, no del score. Si hay direccionales, tono = cobertura × balance. Sin ellos el tono es cero y el balance indefinido. Los umbrales 10 direccionales, 20 intervenciones sustantivas y 100 intervenciones para elegibilidad son operativos, no umbrales de significación.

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

Esto no demuestra que todos los transformers sean inferiores. El benchmark completo y sus decisiones negativas están en [data/benchmark_modelos.json](../data/benchmark_modelos.json).

## Artefactos guardados

Los cinco miembros ajustados se conservan en `modelos/wc600/` con hashes y versiones. La clasificación completa incluye probabilidades no calibradas H/D/N y `score_hd_continuo = P(H)-P(D)`. Estas probabilidades sirven para agregación descriptiva, no deben presentarse como probabilidades calibradas.

No se guardó una tabla explotada de tokens: el vocabulario, IDF y modelos persistidos contienen la representación necesaria, y las frecuencias/n-gramas agregados están en `resultados/analisis_descriptivo/`. Tampoco se generaron embeddings densos, porque no intervienen en W+C+600; quedan reservados para una hipótesis temática posterior.

## Contraste de especificaciones: efectos fijos y calibración

**Panel.** `diferencia_compartidas` sigue siendo el contraste descriptivo principal. `diferencia_efectos_fijos` estima α_A−α_B por mínimos cuadrados en score_it = α_i + γ_t + error_it, con una fila por consejero–reunión observado en la cohorte fija de nueve. Se absorben las reuniones restando su media al score y a cada indicadora de persona (Frisch–Waugh–Lovell). Se omite la última persona en orden alfabético; el contraste no depende de la referencia. Se exige rango completo y se dejan vacíos incluso los contrastes indirectamente identificables sin reuniones comunes. A diferencia del contraste directo, el ajuste usa también terceros y otros períodos y supone diferencias aditivas estables. No identifica preferencias causales.

`error_estandar_ef_cr0_reunion` aplica el sandwich agrupado sin corrección finita: para el contraste c, norma de los valores c′(X′X)⁻¹ X_t′e_t por reunión, con X residualizada. Referencia metodológica: Cameron y Miller (2015), [A Practitioner’s Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317). `compartidas_boot_p025/p975` corresponden **al contraste directo**, no al modelo: percentiles de 5.000 medias de diferencias remuestreando reuniones comunes con reemplazo, semilla 20260918 por par. Ambos métodos permiten dependencia interna pero no resuelven correlación serial entre reuniones, incertidumbre del clasificador ni multiplicidad. No son pruebas para ordenar personas.

De 26 pares con coincidencia temporal por universo (mínimo 18 reuniones), el signo cambia entre contraste directo y ajustado en 3 al incluir todas las intervenciones y 5 al restringir a relevantes. El rango bootstrap directo incluye cero en 11 y 13 casos respectivamente. En completas, Marshall menos De Gregorio pasa de +0,00762 a −0,02576. No se elige un método por el signo obtenido.

**Especialización.** `indice_especializacion_base100` ya equivale a 100 veces el cociente de localización, análogo al índice de Balassa (1965), [DOI](https://doi.org/10.1111/j.1467-9957.1965.tb00050.x). El numerador es la fracción de masa del eje dentro de los seis ejes del perfil y el denominador la misma fracción para el corpus completo, no solo el Consejo. 150 significa 1,5 veces la proporción de referencia. No debe confundirse con el percentil del radar.

### Ensayo de calibración en desarrollo, sin consultar el gold

Ensayo puntual sobre `entrenamiento_wc600.csv` en orden de archivo (1.596 filas, 99 reuniones). `GroupKFold(3)` por reunión sin barajar; dentro de cada partición de desarrollo, primera división `GroupShuffleSplit(test_size=.25, random_state=20260918)` también por reunión. Tamaños ajuste/calibración/evaluación: 752/312/532, 756/309/531 y 708/355/533. Reajuste completo de los cinco miembros según sus pertenencias solo en ajuste, incluidos los vectorizadores. Se calibró el promedio p de las probabilidades finales, no las etapas individuales. Resultados agrupando las predicciones externas a cada pliegue; Brier suma tres cuadrados por fila sin dividir por tres, pérdida logarítmica natural con piso 10⁻¹⁵. Macro-F1 por argmax salvo voto.

| Variante | Brier | Log loss | Macro-F1 |
|---|---:|---:|---:|
| Voto duro | — | — | 0,7172 |
| Promedio sin calibrar | 0,1857 | 0,3537 | 0,7085 |
| Temperatura | 0,1758 | 0,3042 | 0,7085 |
| Sigmoide por clase | 0,1780 | 0,3128 | 0,7193 |
| Isotónica por clase | 0,1823 | 0,7328 | 0,7037 |

Temperatura: softmax(log(p)/T), minimización escalar acotada de la pérdida logarítmica en calibración, T entre 0,1 y 10 (ajustes 0,6211; 0,6078; 0,5425). Adaptación a probabilidades del ensemble, no logits originales de una red; antecedente [Guo et al. (2017)](https://proceedings.mlr.press/v70/guo17a.html). Sigmoide: regresión logística univariada C=1 por clase sobre logit(p_j), no Platt literal. Isotónica sobre la misma entrada con extrapolación recortada. Ambas se normalizan por fila y se conserva p si la suma es cero.

Temperatura reduce ambas pérdidas sin cambiar el argmax. No se transfiere ese T a los artefactos completos: los ajustes usan menos datos, la muestra es seleccionada y no hay validación independiente nueva. La diferencia de Macro-F1 entre sigmoide y voto no acredita superioridad. Se conserva el modelo publicado y se recomienda comprobar temperatura en una muestra independiente antes de sustituir el score. Este ensayo no forma parte de la inferencia productiva.

## Contraste local de NMF

`contraste_nmf.csv` complementa la grilla original. Muestra 0: 57.452 segmentos de al menos 80 caracteres, 11.041 características. Muestras 1–5: cinco sorteos sin reemplazo de 106 de 132 reuniones por sorteo, mismos grupos para cada K. Se mantienen vocabulario e IDF completos y se reajusta NMF. Es sensibilidad condicional a la representación, no evaluación predictiva. No comparar errores brutos entre muestras de distinto tamaño. Alineación por asignación de máximo coseno frente al modelo CD regularizado del mismo K en el corpus completo.

| K | Coseno medio en los cinco sorteos | Peor par alineado | Sorteos con «mercado laboral» en algún top 10 |
|---:|---:|---:|---:|
|12|0,999|0,992|0/5|
|13|0,964|0,054|1/5|
|14|0,959|0,117|3/5|
|15|0,989|0,560|5/5|
|16|0,922|0,090|5/5|
|18|0,939|0,112|5/5|

La presencia del bigrama no prueba que el tema sea autónomo ni que conserve su significado. K=12 muestra la mayor estabilidad media pero no recupera esa señal. En el ajuste completo K=13 ofrece más diversidad (0,992 frente a 0,979) sin un componente laboral claro. K=15 conserva mejor la señal en los sorteos y agrega un componente encabezado por «mantener», «tasa», «mantener tasa»; su diversidad es 0,967. Se conserva K=14 para continuidad de las series y de la revisión semántica existente, no por superioridad estadística. Antes de migrar a K=15 deben revisarse ejemplos y correspondencias de los seis ejes. Cinco sorteos no estiman probabilidades de recuperación precisas.

Con K=14 se cruzaron solver CD o MU y penalización L2 de ambos factores (0 o 0,00005), misma inicialización NNDSVDa y semilla. MU sin penalización aproxima la variante euclídea de [Lee y Seung, Algorithms for Non-negative Matrix Factorization](https://proceedings.neurips.cc/paper/2000/hash/f9d1152547c0bde01830b7e8bd60024c-Abstract.html), no su implementación literal. Frente a CD regularizado alcanza coseno medio 0,9968 y mínimo 0,9797; el error baja de 233,190 a 233,152. No se deduce equivalencia de pesos individuales ni superioridad por contar iteraciones con distintas reglas de parada.

En un cálculo adicional sobre los mismos 45 pares por componente del ajuste de referencia, sumar 10⁻¹² a la probabilidad conjunta en ambos logaritmos (convención de Gensim) cambia NPMI de 0,30418 a 0,32026. En K=13 pasa de 0,31052 a 0,32784 y en K=15 de 0,30650 a 0,32151. No cambia el orden entre esos tres. Es un contraste de fórmula, no una ejecución del pipeline de Gensim ni de c_v.

### Impacto de K sobre los perfiles y las series

Se conservó K=14. Para comprobar si cambiar a K=15 alteraba las conclusiones, se ajustaron ambos modelos CD regularizados sobre la misma matriz completa de segmentos, con los parámetros de `compare_nmf`. Se proyectaron las 9.724 intervenciones H/D/N (incluidas irrelevantes) mediante `transform`, normalizando cada fila por su masa total y manteniendo en cero las filas sin masa. Al ordenar K=14 por prevalencia media, la mayor diferencia absoluta frente a los 136.136 pesos publicados fue 5,58 × 10⁻¹⁴ o menor.

Se emparejaron 14 componentes maximizando la suma de cosenos entre filas de H (mínimo alineado: 0,9440). Se conservaron los conjuntos de componentes de `radar_tematico_metodo.json`; el tema adicional de K=15, encabezado por «mantener» y «tasa», no se asignó a ningún eje. Se sumó la masa de cada eje por consejero en esa función o por año para el conjunto del corpus y se dividió por la masa de los seis ejes del grupo. La tabla resume 100 × |proporción K=15 − proporción K=14|, ponderando cada celda por igual.

| Composición | Celdas | Media (pp) | Máximo (pp) | Cambios del eje con mayor proporción |
|---|---:|---:|---:|---:|
| 9 consejeros × 6 ejes | 54 | 0,1432 | 0,3838 | 0 de 9 |
| 11 años × 6 ejes | 66 | 0,1360 | 0,4047 | 0 de 11 |

Ambos máximos corresponden a entorno externo: Manuel Marfán Lewis y 2006, respectivamente. La mayor diferencia individual del eje laboral fue 0,2746 pp. En 8 de las 54 posiciones por eje cambió el rango, siempre en un puesto. Esto respalda mantener la referencia para estas composiciones; no implica equivalencia estadística, estabilidad de cada intervención ni recuperación del tema laboral al retirar reuniones. Este contraste puntual entre K distintos no es el coseno de `contraste_nmf.csv`, que compara cada ajuste con su referencia del mismo K.

**Lectura del radar.** El campo histórico `puntaje_fifa_percentil_0_100` es un rango medio reescalado: 100 × (rango − 1)/(n − 1). Entre nueve miembros sin empates, un puesto vale 12,5 puntos gráficos, no 12,5 puntos porcentuales de composición. Los empates reciben el rango medio. Cero significa la posición más baja sin empate, no ausencia de discurso. Para interpretar magnitudes, consultar `proporcion_seis_ejes`, `indice_especializacion_base100` y `n_intervenciones`. Un índice 100 representa la proporción del corpus, no el máximo de la escala gráfica.
