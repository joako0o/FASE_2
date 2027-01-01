# Clasificación de postura monetaria del Banco Central de Chile

Análisis de **9.725 intervenciones en 132 reuniones (2005–2015)** del Banco Central de Chile. El proyecto clasifica la orientación monetaria del texto registrado en las actas, describe su evolución y compara el énfasis temático de los participantes.

**[Resultados](#resultados-y-alcance) · [Cómo se construye](#cómo-se-construye) · [Paso a paso](#uso) · [Tablas](#tablas-descriptivas) · [Fórmulas](#fórmulas-y-procedimiento-de-cálculo) · [Documentación](#documentación)**

¿Solo quieres explorar los resultados? No necesitas instalar Python. Empieza por la [orientación anual](resultados/analisis_descriptivo/orientacion_anio.csv), la [comparación entre consejeros](resultados/analisis_descriptivo/comparacion_consejeros.csv) o los [14 tópicos y sus términos](resultados/analisis_descriptivo/topicos_modelo_nmf.csv).

## Cómo se construye

El punto de partida es el [corpus ya segmentado](data/corpus_bcch_2005_2015.csv), no los PDF de las actas. El proyecto responde dos preguntas distintas: **qué postura expresa cada intervención** y **de qué temas se habla**. La clasificación de postura es supervisada; el modelo temático descubre patrones del texto sin usar las etiquetas humanas de temas.

```mermaid
flowchart TD
    C["Corpus · 132 reuniones · 9.725 intervenciones"] --> P
    E["Entrenamiento · 1.596 etiquetas"] -->|ajuste previo| M["5 modelos W+C+600 guardados"]
    M --> P["1 · modelo_final.py<br/>Relevancia → postura → voto"]
    P --> F["Clasificación publicada · 9.725 predicciones"]
    F --> A["2 · analisis_resultados.py<br/>Unión por intervencion_id"]
    C --> A
    E --> A
    G["Evaluación humana · 300 casos"] --> A
    A --> T["Tabla maestra · 9.725 filas con procedencia"]
    T --> I["Orientación y consejeros<br/>9.724 analizables · 7.813 relevantes"]
    T --> N["Texto de las 9.724 analizables<br/>NMF K=14 → 6 ejes y radar"]
    A --> V["Acuerdos y votos reconstruidos"]
    R["Revisión de votos"] --> V
    I --> W["3 · preparar_datos_web.py"]
    N --> W
    V --> W
    T --> W
    C --> W
    W --> J["datos_web/ · JSON para el frontend"]
```

**Cómo seguir una intervención.** Busca su `intervencion_id` en el corpus para leer el texto, en la [clasificación](resultados/clasificacion_wc600_9725.csv) para consultar `prediccion_v3` y en la [tabla maestra](resultados/analisis_descriptivo/tabla_maestra.csv) para ver `etiqueta_analisis` y `procedencia_etiqueta`. La predicción del modelo y la etiqueta usada para contar pueden diferir.

| Fuente de la postura analizada | Filas | Tratamiento |
|---|---:|---|
| Entrenamiento | 1.596 | Se usa la etiqueta humana validada. |
| Evaluación (gold) | 300 | 299 etiquetas evaluables y una no decidible. El gold no entrena el modelo. |
| Resto del corpus | 7.829 | Se usa la predicción de W+C+600. |

La fila no decidible permanece en la tabla maestra, pero no se cuenta como neutral. De ahí salen las **9.724** filas con postura H (restrictiva), D (expansiva) o N (neutral). Las **7.813** relevantes son un subconjunto, no un segundo corpus. Para interpretar estas categorías, consulta el [manual de etiquetado](docs/CODEBOOK.md).

## Resultados y alcance

El modelo formal es **W+C+600**: TF-IDF de palabras y caracteres, regresión logística en dos etapas y voto de cinco miembros agrupados. En la evaluación ciega agrupada obtuvo:

| Accuracy | Macro-F1 | F1-HD | F1 H | F1 D | Recall D | Errores |
|---:|---:|---:|---:|---:|---:|---:|
| 0,8562 | 0,7463 | 0,6632 | 0,7111 | 0,6154 | 0,7619 | 43/299 |

Superó de forma robusta al modelo anterior C+89. El análisis factorial mostró que la mayor parte de la mejora proviene de las 600 anotaciones adicionales; el aporte incremental de caracteres frente a C+600 es pequeño e incierto. Esta distinción está preservada en la documentación.

El gold es una muestra enriquecida, no una muestra de prevalencia natural. Las 299 decisiones evaluables se distribuyen en 33 reuniones excluidas del ajuste final, con exposición histórica durante el desarrollo. La concordancia con el gold no mide acuerdo entre personas independientes.

### Orientación monetaria

| Universo | H | D | N | Total | Predicciones | Cobertura H/D |
|---|---:|---:|---:|---:|---:|---:|
| Todas H/D/N |499|360|8865|9724|7829|8,83 %|
| H/D/N con relevancia 1 |499|360|6954|7813|6179|10,99 %|

Los [resultados por año](resultados/analisis_descriptivo/orientacion_anio.csv), reunión, actor y actor–año contienen ambos universos en `orientacion_*.csv`. La primera vista describe todas las intervenciones analizables; la segunda condiciona a relevancia 1. De 7.814 relevantes, una carece de postura decidible. Las 1.911 irrelevantes ya figuraban como neutrales. Los archivos `indices_*`, los tópicos y el léxico utilizan el universo completo H/D/N.

Cada intervención pesa igual. Los conteos separan entrenamiento, gold y predicción. En 103 reuniones hay menos de diez casos direccionales (`balance_inestable`); es una advertencia descriptiva, no una prueba estadística. Ni las intervenciones de una misma reunión ni las distintas fuentes de etiquetas deben tratarse como muestras independientes.

## Estructura

```text
├── README.md                          Guía principal, arquitectura y fórmulas
├── requirements.txt                   Versiones fijadas de las dependencias
├── Makefile                           Comandos estandarizados (install, test, cotejo, web)
├── CONTRIBUTING.md                    Flujo, estilo y checklist para contribuir
├── CHANGELOG.md                       Cambios notables por versión
├── data/
│   ├── corpus_bcch_2005_2015.csv       Fuente canónica única del texto del corpus
│   ├── entrenamiento_wc600.csv         Entrenamiento final (1.596 filas)
│   ├── evaluacion_ciega_gold.csv       Gold estándar ciego (300 filas)
│   ├── revision_votos_actores.csv     Revisión asistida de votos
│   ├── predicciones_evaluacion_ciega.csv
│   ├── resultados_evaluacion_ciega.json
│   ├── analisis_factorial.json
│   └── benchmark_modelos.{csv,json}
├── modelos/wc600/                    Cinco miembros persistidos y manifiesto
├── resultados/
│   ├── clasificacion_wc600_9725.csv  Predicciones y probabilidades sin texto duplicado
│   └── analisis_descriptivo/         Índices, acuerdos, votos, tópicos K=14 y radar
├── datos_web/                         Paquete generado bajo demanda para scrollytelling
├── docs/
│   ├── README.md                      Índice de documentación (por tipo de lector)
│   ├── PRACTICAS.md                   Mejores prácticas y auditoría del repositorio
│   ├── CODEBOOK.md                   Criterios formales de postura H/D/N
│   ├── METODOLOGIA_Y_BENCHMARK.md    Pipeline W+C+600, análisis factorial y benchmark
│   ├── RESULTADOS_LIMITACIONES.md    Evaluación, alcance y límites inferenciales
│   ├── FASE3_COTEJO_IDEAS.md          Ideas Fase 3 probadas contra los datos
│   └── adr/                           Decisiones arquitectónicas (ADR-001…ADR-003)
├── scripts/
│   ├── README.md                     Qué hace cada script y orden de ejecución
│   ├── modelo_final.py
│   ├── analisis_resultados.py
│   ├── preparar_datos_web.py
│   └── cotejo_fase3.py
└── tests/test_proyecto_esencial.py
```

## Uso

Las predicciones y tablas ya están publicadas. **Para comprobar la entrega basta con los pasos 1 y 2.** Los demás son opcionales. Ejecuta los comandos desde la raíz del repositorio con Python 3.11 y una terminal de Linux o macOS. En Windows usa `.venv\Scripts\python.exe` en lugar de `.venv/bin/python`.

> **Comandos resumidos**: `make install` (dependencias), `make test` (pruebas), `make cotejo` (cotejo Fase 3), `make web` (datos_web). `make help` lista los targets.

### 1. Preparar el entorno

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 2. Verificar los archivos y ejecutar las pruebas

```bash
.venv/bin/python scripts/modelo_final.py verificar
.venv/bin/python -m unittest discover -s tests
```

Espera `"estado": "íntegro"` y `OK`. El primer comando comprueba los hashes declarados de los insumos, modelos, clasificación y análisis. Las pruebas contrastan las tablas y generan los JSON web en un directorio temporal. Si falla la integridad, revisa los archivos señalados antes de reconstruir nada.

### 3. Generar los datos web a partir de las tablas publicadas

```bash
.venv/bin/python scripts/preparar_datos_web.py --sobrescribir
```

Actualiza los archivos generados en `datos_web/`. Para conservar una exportación existente, usa `--salida ruta_nueva` en vez de `--sobrescribir`. El resultado es un [paquete de datos](datos_web/README.md), no un servidor ni una página web.

### 4. Repetir la predicción sin reentrenar

```bash
.venv/bin/python scripts/modelo_final.py predecir data/corpus_bcch_2005_2015.csv predicciones_corpus.csv --cargar-modelos modelos/wc600
```

Elige una ruta de salida que no exista. El CSV nuevo conserva las columnas de entrada, incluido el texto; para contrastarlo con la publicación compara `prediccion_v3` por `intervencion_id`, no el hash de ambos CSV. **Este archivo no reemplaza la clasificación publicada ni alimenta automáticamente el paso 5.**

### 5. Reconstruir el análisis desde la clasificación publicada

> **Esta operación reemplaza tablas versionadas.** Hazla en una copia limpia si quieres comparar resultados. No requiere ejecutar el paso 4.

```bash
.venv/bin/python scripts/analisis_resultados.py --sobrescribir
.venv/bin/python scripts/preparar_datos_web.py --sobrescribir
.venv/bin/python scripts/modelo_final.py verificar
.venv/bin/python -m unittest discover -s tests
```

El análisis lee `resultados/clasificacion_wc600_9725.csv`, reajusta NMF, ejecuta los contrastes y actualiza las tablas y su manifiesto. Por eso se vuelve a generar el paquete web **después** del análisis. Verificar el nuevo manifiesto comprueba integridad interna, no igualdad con la entrega anterior; para eso compara las salidas con la copia original.

## Clasificación completa disponible

El modelo ya fue ejecutado sobre las 9.725 intervenciones. El resultado está en `resultados/clasificacion_wc600_9725.csv`, con las cinco predicciones individuales, el voto final, el rol de cada fila y señales de acuerdo entre miembros. También conserva `pred_relevancia_v3`, `prob_relevancia_no_calibrada` y `acuerdo_relevancia_miembros`, lo que permite filtrar relevancia sin inferirla desde H/D/N. `resultados/resumen_clasificacion.json` contiene distribuciones y conteos por año.

## Actores y decisiones

Actualmente `resultados/analisis_descriptivo/indices_por_actor.csv` contiene el primer perfil cuantitativo: intervenciones, H/D/N, tono general, balance, cobertura y score continuo medio para 55 actores. `data/actores_metadata.csv` recupera la tabla histórica de nombres, cargos y fechas observadas, pero debe tratarse como **incompleta**: solo tres filas tenían verificación externa y los campos de nominación, formación y trayectoria permanecían vacíos. No se deben completar automáticamente ni usar como controles hasta documentarlos con fuentes confiables.

El registro de acuerdos y votos es una **extracción textual exploratoria**, no una votación individual certificada. `base_votos_acta_actor.csv` conserva la acción extraída, la inferencia por unanimidad, la revisión asistida, las cantidades de origen y las finales. Las columnas `fuente_magnitud_pb` y `fuente_tpm_objetivo` distinguen extracción, revisión, cálculo e imputación. Mantener implica 0 pb; bajar **a** 50 pb indica un nivel de 0,50 %, distinto de bajar **en** 50 pb. Si hay cambio individual y TPM previa, se calcula el objetivo antes de recurrir al acuerdo. La consistencia aritmética no demuestra la corrección del voto.

La base reúne **649 pares reunión–consejero**: 516 acciones se extrajeron de formulaciones explícitas de voto, 87 se infirieron separadamente porque el acta declara unanimidad y 45 se resolvieron mediante revisión textual asistida documentada en `data/revision_votos_actores.csv`. Solo quedó un caso como `no_extraido`: Sebastián Claro en noviembre de 2009, porque su intervención discute la salida de la FLAP pero no formula inequívocamente su acción sobre la TPM. Los 132 acuerdos institucionales tienen acción y TPM objetivo: 80 mantenciones, 35 alzas y 17 bajas. Hay nueve votos cuya acción final difiere del acuerdo, candidatos naturales a disenso. Toda extracción conserva fragmento, texto, criterio y procedencia; `voto_accion` nunca mezcla inferencias, `voto_accion_con_inferencia` añade solo unanimidad y `voto_accion_final` incorpora además la revisión asistida. Ninguna revisión asistida debe presentarse como validación humana. Las tendencias anuales tampoco separan inclinación personal del ciclo macroeconómico o del cambio en composición temática; `variacion_anual_por_actor.csv` es descriptivo, no la estimación de $\alpha_i$ y $\beta_i$.

La clasificación se basa en el cargo de cada intervención. Las funciones subrogantes conservan su categoría: tanto «Ministra de Hacienda (S)» como «Ministro de Hacienda (S)» pertenecen a `hacienda_gobierno`. `staff_tecnico` agrupa al personal del Banco fuera del Consejo, incluidas funciones jurídicas como «Fiscal y Ministro de Fe». Los cargos no reconocidos detienen la generación para exigir revisión. La dispersión web entre consejeros usa las medias individuales solo sobre intervenciones con postura H/D/N; el explorador conserva también el registro no decidible.

El catálogo web distingue **55 personas y 61 perfiles**. Seis personas figuran en dos funciones. `persona_id` agrupa las funciones de una misma persona; `perfil_id` y su alias `actor_id` identifican la combinación de persona y función. Los recuentos, series anuales, tópicos y radares de la ficha corresponden al perfil. El vocabulario distintivo se calcula por persona y se identifica con `alcance_vocabulario`. Un balance sin casos direccionales se representa como `null`.

La modalidad del acuerdo requiere una fórmula de votación en contexto de decisión monetaria. Se identifican 82 reuniones con evidencia de unanimidad, una de mayoría y 49 sin modalidad determinada. `no_indicado` significa que no se encontró evidencia inequívoca con estas reglas, no que hubiera disenso. Las menciones a la mayoría de precios, productos o economías no clasifican la votación.

### Comparación con el acuerdo

`coincide_final_con_acuerdo` se conserva por compatibilidad y equivale a `coincide_direccion`. Los campos `coincide_magnitud` y `coincide_tpm_objetivo` comparan por separado el tamaño absoluto del cambio en pb y el nivel en %. `coincide_decision_completa` exige las tres coincidencias; si falta un dato indica `no_determinado`.

De 649 pares, 632 coinciden en los tres campos, 11 difieren y 6 no permiten la comparación completa. Dos de las 11 diferencias corresponden a acciones de igual dirección pero distinta magnitud. No son 11 disensos certificados. `depende_del_acuerdo` señala inferencia por unanimidad o cantidades completadas con el acuerdo o la mediana de la reunión. De las 632 coincidencias, 108 tienen esa marca. Su ausencia tampoco acredita un voto observado: los campos de fuente indican si hubo cálculos con la TPM previa o revisión asistida.

## Tablas descriptivas

- `indices_por_tipo_y_actor.csv` e `indices_actor_por_anio.csv`: H/D/N, tono general, balance, cobertura y score medio, separando `miembro_consejo`, `staff_tecnico`, `hacienda_gobierno` y `consejo_institucional`;
- `variacion_anual_por_actor.csv`: primer y último score anual, cambio, mínimo, máximo, rango y pendiente descriptiva para actores con al menos 20 intervenciones y dos años;
- `topicos_modelo_nmf.csv`, `asignacion_topicos_modelo_nmf.csv` y `topicos_modelo_por_{reunion,anio,actor}.csv`: patrones temáticos descubiertos de forma no supervisada exclusivamente desde el texto, sin entregar `topico_humano` ni `keywords_humano` al modelo;
- `vocabulario_{frecuente,distintivo}_por_actor.csv`: 20 n-gramas sustantivos por actor con al menos 20 intervenciones sustantivas; el segundo usa log-odds contra el resto;
- `acuerdo_consejo_por_reunion.csv`: acción, magnitud, TPM objetivo, unanimidad/mayoría y texto fuente del acuerdo institucional para las 132 reuniones;
- `base_votos_acta_actor.csv`: base larga reunión–consejero que une cada voto individual con el acuerdo del Consejo y conserva texto, procedencia e inferencias separadas;

### Comparar consejeros en el mismo contexto

[Consejeros por reunión](resultados/analisis_descriptivo/consejeros_por_reunion.csv) presenta la media del score no calibrado de las intervenciones H/D/N de cada consejero. `score_relativo` resta la media de los demás consejeros con datos en esa misma reunión, dando igual peso a cada persona y excluyendo al propio consejero. `n_pares` indica cuántos contribuyen a esa referencia. Sin pares no se calcula una diferencia.

[Comparación por pares](resultados/analisis_descriptivo/comparacion_consejeros.csv) fija una cohorte de nueve miembros con al menos 100 intervenciones analizables en el universo completo y conserva esa cohorte al filtrar por relevancia. Todas las diferencias son **A menos B**:

- `diferencia_historica`: media por intervención de cada persona durante todo su periodo observado.
- `diferencia_medias_reunion`: mismo periodo de cada persona, pero cada reunión pesa igual.
- `diferencia_compartidas`: media de las diferencias en las reuniones con datos de ambos. Si `n_compartidas` es cero, queda vacía, no indica empate.
- `diferencia_efectos_fijos`: contraste ajustado por reunión. Su error estándar agrupado no es el intervalo bootstrap de la diferencia directa. [Método y límites](docs/METODOLOGIA_Y_BENCHMARK.md#contraste-de-especificaciones-efectos-fijos-y-calibración).

Diez de los 36 pares no comparten reuniones. Entre los 26 restantes, la diferencia histórica y la emparejada tienen signos opuestos en 12 pares del universo completo y 10 del relevante. Cambian tanto la ponderación como los periodos comparados. No es un ranking de preferencias estructurales ni una estimación causal.

Las cuatro tablas `orientacion_*` y la tabla por consejero y reunión incluyen `score_sin_entrenamiento` y su denominador `n_sin_entrenamiento`. Excluyen las filas usadas en el ajuste, no todas las reuniones de entrenamiento. El promedio completo pasa de 0,006297 (9.724 filas) a 0,000955 (8.128); el signo anual se conserva en los once años. Cambia la composición de la muestra: este contraste no mide por sí solo el sobreajuste. No se reentrena el modelo y el gold evaluable permanece en el contraste.


Según las **anotaciones humanas históricas**, los tres tópicos principales varían: De Gregorio y Vergara concentran primero `debate`; Desormeaux y Vial, `escenario_internacional`; Marshall, `debate`; Marfán, `debate` y `mercados_financieros`; Claro, `debate`, `escenario_internacional` y `mercados_financieros`. Estas afirmaciones no deben atribuirse a W+C+600 ni al modelo temático. Las tablas conservan conteos y proporciones para no confundir volumen de habla con especialización. El vocabulario frecuente muestra uso; el distintivo, sobrerrepresentación. Ambos excluyen apertura/cierre, comunicado y decisión final, pero todavía pueden reflejar estilo y función institucional además de contenido económico.

### Tópicos descubiertos por un modelo, sin anotaciones humanas

Para responder una pregunta distinta se ajustó un modelo **NMF no supervisado** sobre TF-IDF de 57.452 oraciones de al menos 80 caracteres. Recibe solo texto: la lista de columnas humanas utilizadas está vacía y se registra así en `topicos_modelo_metodo.json`. Los IDs no llevan nombres sustantivos impuestos; `etiqueta_automatica_top5` concatena literalmente los cinco términos de mayor peso.

#### Selección de la segmentación y prueba K=6

`segmentacion_nmf_benchmark.csv` compara $K=6,8,10,12,14,16,18,20,22,24$ mediante error de reconstrucción, coherencia NPMI, diversidad de términos, redundancia coseno, estabilidad entre inicializaciones y concentración de prevalencia. También se contrastan oración, intervención y actor–reunión en `segmentacion_nmf_unidades.csv`.

K=6 obtiene la mayor coherencia NPMI (0,350) y estabilidad prácticamente perfecta, pero un solo componente concentra 46,1% de la masa temática. Sus seis componentes son: actividad/crecimiento; División Estudios/estructura; inflación mezclada con tipo de cambio; política monetaria genérica; Estados Unidos/internacional; y puntos base. Por tanto, solo unos tres son dominios económicos sustantivos comparables. Véase `segmentacion_nmf_k6_topicos.csv`.

K=14 mantiene estabilidad de 0,99999, diversidad top-10 de 0,979 y reduce la prevalencia máxima a 14,8%; en el corpus completo separa actividad, trabajo, inflación, commodities, tipo de cambio y tasas. K=16 pierde estabilidad relativa (0,961) y K=18 reduce diversidad (0,956). La extensión confirma la fragmentación: K=20 baja a 0,930 de diversidad y 0,946 de estabilidad; K=22 a 0,918 y 0,926; K=24 recupera estabilidad, pero la diversidad cae a 0,913 y divide actividad/crecimiento, inflación/expectativas, horizontes de tasas y escenario externo en pares parcialmente solapados. El error de reconstrucción mejora mecánicamente —solo 1,1% de K=6 a K=14 y 2,0% hasta K=24—, por lo que no se utilizó solo.

La oración se conserva como unidad de ajuste. La intervención completa tiene menor diversidad (0,836) y produce más componentes de apertura, votación y cierre; actor–reunión eleva la redundancia temática a 0,234. Se conserva **K=14** como referencia descriptiva. La estabilidad anterior solo cambia inicializaciones. En `contraste_nmf.csv`, al variar reuniones, el bigrama «mercado laboral» figura entre los diez términos principales de algún componente en 3 de 5 muestras con K=14 y 5 de 5 con K=15. Interpretar el eje laboral con cautela. [Método y resultados](docs/METODOLOGIA_Y_BENCHMARK.md#contraste-local-de-nmf).

La auditoría de `auditoria_nombres_topicos_nmf.csv` contrasta los 20 términos principales con cinco intervenciones representativas por componente y registra nombre alternativo, tipo, confianza y límite. El resultado obliga a matizar la lectura inicial: hay ocho componentes económicos sustantivos, dos de decisión o medición mixta y cuatro institucionales, temporales o documentales. En particular, el tema 05 se renombra **“Decisión, mantención y acuerdo de TPM”**, no política monetaria general; el 07, **“Coyuntura reciente y comparación con el último IPoM”**; el 11 es una transición de presentaciones; y el 14 se corrige a **“Magnitudes en puntos base: TPM y diferenciales”**, porque sus ejemplos incluyen CDS y spreads además de cambios de tasa. Los nombres son glosas auditadas posteriores al modelo, no etiquetas aprendidas ni verdades ontológicas.

NMF permite mezclas: cada intervención conserva pesos para los 14 componentes, además del primero y segundo más fuertes y una medida de entropía. Por eso estos resultados deben describirse como **tópicos del modelo NMF**, no como tópicos de W+C+600: W+C+600 clasifica postura H/D/N y nunca fue entrenado para detectar temas.

### Perfiles temáticos relativos

`radar_tematico_actores.csv`, su versión ancha y `radar_tematico_metodo.json` dejan calculado y documentado un radar de seis ejes con nombres auditados: actividad/demanda/ciclo; mercado laboral/empleo; inflación/expectativas/meta; entorno externo/commodities/economías; tipo de cambio real/nominal; y tasas de interés/plazos. Se excluyen los componentes técnicos, institucionales, temporales y de presentación; también decisión/acuerdo de TPM por circularidad y magnitudes en puntos base porque mezcla cambios de TPM con spreads y CDS.

Para cada eje se suman sus pesos NMF, se promedian por actor, se renormalizan entre los seis ejes, se comparan con la proporción del corpus (índice base 100) y se convierten a rango medio reescalado 0–100 entre miembros del Consejo con al menos 100 intervenciones. El archivo conserva el peso bruto, proporción, índice y rango; este último sirve para dibujar la tarjeta, pero es grueso porque solo nueve actores cumplen el umbral. Un valor alto significa **mayor énfasis relativo**, nunca habilidad, calidad o influencia. Las palabras distintivas deben mostrarse como etiquetas complementarias, no como ejes variables del radar.

**Cómo leer la escala:** sin empates, un puesto entre nueve consejeros vale 12,5 puntos gráficos, no 12,5 puntos porcentuales de participación. Al contrastar K=14 con K=15, la composición cambió en promedio 0,143 pp por consejero y eje y 0,136 pp por año y eje. No cambió el eje predominante de ningún consejero ni año. [Método y límites del contraste](docs/METODOLOGIA_Y_BENCHMARK.md#impacto-de-k-sobre-los-perfiles-y-las-series).

### Evolución temporal de los tópicos del modelo

Los mismos seis ejes se agregan en `evolucion_topicos_modelo_por_reunion.csv` y `evolucion_topicos_modelo_anual.csv`, de modo que las tarjetas y la serie temporal usen exactamente la misma definición. La tabla por reunión contiene las 132 actas × 6 ejes, proporción condicionada a esos ejes, índice contra el corpus, ranking, media móvil retrospectiva de 12 reuniones y cambio contra doce reuniones antes. `evolucion_topicos_modelo_resumen.csv` registra extremos y pendiente descriptiva; el método queda congelado en JSON.

La evolución anual muestra patrones plausibles, no monotónicos: actividad/demanda/ciclo alcanza su máximo en 2009 (24,7% de los seis ejes) después de su mínimo de 2008 (16,4%); entorno externo/commodities/economías culmina en 2011 (38,0%); inflación/expectativas/meta cae a un mínimo en 2013 (8,6%) y llega a su máximo en 2015 (13,9%); tipo de cambio real/nominal alcanza su máximo en 2010 (12,6%); y tasas de interés/plazos pierde participación desde 12,2% en 2005 a 7,8% en 2015. Mercado laboral/empleo resulta comparativamente estable. Son cambios en atención textual relativa, no medidas directas de importancia económica ni efectos causales.

## Fórmulas y procedimiento de cálculo

### 1. Representación TF-IDF

Para un término o n-grama $t$ en una intervención $d$, el modelo usa frecuencia sublineal:

$$
\operatorname{tf}(t,d)=
\begin{cases}
1+\log(c_{t,d}), & c_{t,d}>0,\\
0, & c_{t,d}=0,
\end{cases}
$$

donde $c_{t,d}$ es el número de apariciones. El IDF suavizado de `scikit-learn` es:

$$
\operatorname{idf}(t)=\log\left(\frac{1+N}{1+\operatorname{df}(t)}\right)+1,
$$

con $N$ intervenciones de entrenamiento y $\operatorname{df}(t)$ intervenciones que contienen $t$. La característica previa a normalización es:

$$
\operatorname{tfidf}(t,d)=\operatorname{tf}(t,d)\operatorname{idf}(t).
$$

Cada vector se normaliza con norma L2, que es el valor predeterminado de `TfidfVectorizer`:

$$
\widehat{x}_d=\frac{x_d}{\lVert x_d\rVert_2}.
$$

El sistema combina dos bloques mediante `FeatureUnion`:

$$
x_d=[x_d^{\text{palabras}},\;w_c x_d^{\text{caracteres}}],
$$

con peso de palabras igual a 1 y pesos de caracteres $w_c=(1,0;\;0,5;\;1,0;\;1,0;\;1,0)$ para los cinco miembros.

Parámetros de los n-gramas:

| Etapa | Palabras | Caracteres | Filtros |
|---|---|---|---|
| A: relevancia | 1-gramas | `char_wb` 3–5 | palabras `min_df=3`, `max_df=0,9`; caracteres `min_df=3`, `max_df=0,98` |
| B: H/D/N | 1–4 gramas | `char_wb` 3–5 | mismos filtros; máximo 120.000 características de caracteres en ambas etapas |

En ambas etapas se convierten los textos a minúsculas, se normalizan acentos Unicode y se utiliza frecuencia sublineal.

### 2. Regresión logística

Cada etapa emplea regresión logística con regularización L2, `C=2,0`, máximo 2.000 iteraciones y semilla 20260915. En términos generales se minimiza:

$$
\mathcal{L}(\beta)=-\sum_i w_{y_i}\log P(y_i\mid x_i)+\lambda\lVert\beta\rVert_2^2,
$$

Para `lbfgs` de scikit-learn 1.9.1, en esta escala de suma ponderada $\lambda=1/(2C)$ y el intercepto no se penaliza. `class_weight="balanced"` asigna a la clase $k$:

$$
w_k=\frac{n}{K n_k},
$$

con $n$ casos de entrenamiento, $K$ clases y $n_k$ casos de la clase $k$.

### 3. Arquitectura de dos etapas

- La etapa A predice relevancia monetaria $R\in\{0,1\}$.
- La etapa B predice H, D o N entre los casos relevantes del entrenamiento.
- En la clasificación dura, si A predice $R=0$, el resultado es N; si predice $R=1$, se utiliza la clase de B.

Para los puntajes continuos se combinan las probabilidades de cada miembro:

$$
P(H)=P(R=1)P_B(H),
$$

$$
P(D)=P(R=1)P_B(D),
$$

$$
P(N)=P(R=0)+P(R=1)P_B(N).
$$

Luego se promedian las probabilidades de los cinco miembros. El puntaje continuo es:

$$
s_i=\overline{P_i(H)}-\overline{P_i(D)}\in[-1,1].
$$

Estos valores se guardan como **no calibrados**. La etiqueta final dura es el voto por pluralidad de los cinco miembros, con desempate fijo H, D, N. No se obtiene tomando necesariamente el máximo de las probabilidades promedio.

### 4. Entrenamiento, agrupación y purga

El entrenamiento final contiene 1.596 intervenciones únicas. Cada uno de los cinco miembros recibe las filas indicadas en la columna `miembros`, con tamaños 1.494, 1.450, 1.453, 1.473 y 1.466. La evaluación se agrupó por `meeting_id` para impedir que una reunión apareciera a ambos lados del ajuste. La purga textual depende de la normalización aplicada. Al eliminar también la puntuación queda una fórmula institucional repetida en reuniones distintas; véase [el contraste de sensibilidad](docs/RESULTADOS_LIMITACIONES.md#coincidencias-textuales-entre-reuniones).

Las 33 reuniones de la evaluación ciega fueron excluidas completamente del ajuste prospectivo. De 300 decisiones humanas cerradas, una quedó como `no_puedo_decidir`; las métricas se calcularon sobre 299.

### 5. Métricas de clasificación

Para cada clase $k$:

$$
\operatorname{Precision}_k=\frac{VP_k}{VP_k+FP_k},\qquad
\operatorname{Recall}_k=\frac{VP_k}{VP_k+FN_k},
$$

$$
F1_k=\frac{2\,\operatorname{Precision}_k\operatorname{Recall}_k}{\operatorname{Precision}_k+\operatorname{Recall}_k}.
$$

Las métricas agregadas son:

$$
\operatorname{Accuracy}=\frac{\text{aciertos}}{n},
$$

$$
\operatorname{MacroF1}=\frac{F1_H+F1_D+F1_N}{3},
$$

$$
F1_{HD}=\frac{F1_H+F1_D}{2}.
$$

También se cuentan directamente desde la matriz de confusión ordenada H, D, N:

- inversiones: $H\rightarrow D+D\rightarrow H$;
- omisiones: $H\rightarrow N+D\rightarrow N$;
- falsas direcciones: $N\rightarrow H+N\rightarrow D$;
- errores: todos los casos fuera de la diagonal.

### 6. Incertidumbre agrupada

Las diferencias entre modelos se evaluaron mediante 10.000 remuestras bootstrap con semilla 20260917. En cada remuestra se seleccionaron con reemplazo las 33 reuniones completas, no filas individuales. Para cada métrica se calcularon percentiles 2,5, 50 y 97,5, además de la proporción de remuestras donde la diferencia fue positiva.

### 7. Etiqueta utilizada para el análisis del corpus

La tabla maestra utiliza la mejor evidencia disponible, en este orden:

1. etiqueta validada de las 1.596 filas de entrenamiento;
2. gold de las 299 filas ciegas decidibles;
3. predicción W+C+600 para 7.829 filas restantes;
4. separación explícita del único caso no decidible.

La columna `procedencia_etiqueta` permite distinguir observaciones etiquetadas y predichas.

### 8. Agregación por documento, año, tópico y actor

El cociente de tono coincide con el [código de Shah, Paturi y Chava (2023)](https://github.com/gtfintechlab/fomc-hawkish-dovish/blob/98646987452b326507479cf641571b33814bb73f/code_market_analysis/aggregate_measure.py#L22-L41) para grupos no vacíos. Aquí se cuentan intervenciones, no oraciones.

Sea un grupo con conteos H, D y N y total $T=H+D+N$. Se calculan:

$$
\text{tono neto general}=\frac{H-D}{T},
$$

$$
\text{balance direccional}=\frac{H-D}{H+D},
$$

$$
\text{cobertura direccional}=\frac{H+D}{T}.
$$

Además se reportan $H/T$, $D/T$, $N/T$ y la media del puntaje continuo $s_i$. Si $H+D=0$, el balance direccional queda vacío. Así se conservan dos vistas: la composición completa H/D/N y la orientación condicionada a los casos H/D.

### 9. Palabras y n-gramas descriptivos

El léxico utiliza `CountVectorizer` con minúsculas, normalización de acentos, n-gramas de una a cuatro palabras y `min_df=5`. Se excluyen apertura/cierre, acuerdo/comunicado y decisión TPM para comparar actores con al menos veinte intervenciones sustantivas.

Se adapta el log-odds informativo de Monroe, Colaresi y Quinn (2008). La masa $\alpha_0=1000$ y el suavizado +1 son decisiones de FASE_2, no constantes del artículo. $n_A$ y $n_B$ suman ocurrencias de n-gramas del vocabulario retenido, no intervenciones. El valor $z$ ordena términos; no prueba significación estadística. Para término $j$, grupos A y B y conteos $c_{Aj},c_{Bj}$:

$$
\alpha_j=1000\frac{c_{Aj}+c_{Bj}+1}{\sum_l(c_{Al}+c_{Bl})+V},
$$

$$
\delta_j=\log\frac{c_{Aj}+\alpha_j}{n_A+\alpha_0-c_{Aj}-\alpha_j}
-\log\frac{c_{Bj}+\alpha_j}{n_B+\alpha_0-c_{Bj}-\alpha_j},
$$

$$
z_j=\frac{\delta_j}{\sqrt{1/(c_{Aj}+\alpha_j)+1/(c_{Bj}+\alpha_j)}}.
$$

Con las masas alternativas 100 y 10.000 se conservan respectivamente 540 y 527 de los 540 pares actor–término del top 20. Con pseudoconteos empíricos sin reescalar permanecen 330. Las tres columnas `top20_*` indican pertenencia a cada lista alternativa, no estabilidad del orden. Véase la [justificación del prior](docs/METODOLOGIA_Y_BENCHMARK.md#léxico-qué-cambia-respecto-del-método-publicado).

El contraste compara cada actor con el resto. Es una asociación descriptiva, no una regla causal de etiquetado.

### 10. Tópicos del modelo

`topico_humano` y `keywords_humano` son anotaciones históricas y no se usan para ajustar NMF.

El análisis independiente NMF forma una matriz TF-IDF de oraciones con n-gramas de una y dos palabras, `min_df=12`, `max_df=0,5` y máximo 20.000 características. Tras el benchmark de diez valores de $K$ y tres unidades textuales, se seleccionan 14 componentes sobre oraciones. Con inicialización `nndsvda` y semilla 20260918, factoriza aproximadamente:

$$
X\approx WH,\qquad W\ge 0,\quad H\ge 0,
$$

donde cada fila de $W$ contiene los pesos temáticos y cada fila de $H$ los pesos de términos de un componente. Cuando hay masa positiva, los pesos suman uno y el tópico dominante es el de mayor peso. Las 80 intervenciones sin masa no tienen tópico dominante. Este ajuste usa texto, no las columnas humanas, y es exploratorio: el número de componentes y el preprocesamiento siguen siendo decisiones metodológicas, y los términos requieren interpretación posterior.

No se generaron embeddings densos. NMF usa la matriz TF-IDF dispersa y no forma parte del clasificador formal W+C+600.

## Datos preparados para el scrollytelling

`datos_web/` es la interfaz estable entre este repositorio analítico y la página. Se genera exclusivamente con `scripts/preparar_datos_web.py`: no se deben copiar resultados a mano ni editar sus JSON. Contiene resumen, metodología y advertencias, series generales, tópicos auditados, cruce tópico–H/D/N, estructura por quintil documental, perfiles de actores, 132 fichas de reuniones y las 9.725 intervenciones divididas en once archivos anuales para carga diferida.

El explorador puede filtrar por reunión, actor, tipo de actor, relevancia, orientación, procedencia humana/modelo y tópico. Cada intervención mantiene probabilidades no calibradas, acuerdo del ensamble, tópico principal/secundario y los 14 pesos NMF. Las etiquetas humanas históricas viven en un objeto separado y explícito. `datos_web/README.md` documenta qué debe cargar primero el frontend; `datos_web/manifest.json` registra tamaño y SHA-256 de cada archivo.

La estructura por quintiles describe la posición dentro del acta publicada, no duración ni tiempo de palabra. Las actas deben presentarse como **secuencias de intervenciones reconstruidas desde el registro institucional**, nunca como transcripciones estenográficas. El paquete tampoco autoriza inferencias de habilidad, personalidad permanente, persuasión, influencia o causalidad.

## Documentación

- [Índice de documentación](docs/README.md) — todo lo que no cabe en este README, clasificado por tipo de lector.
- [Mejores prácticas y auditoría del repositorio](docs/PRACTICAS.md)
- [Origen de las fórmulas, adaptaciones y límites](docs/METODOLOGIA_Y_BENCHMARK.md#procedencia-de-las-fórmulas)
- [Criterios de etiquetado](docs/CODEBOOK.md)
- [Método y comparación de modelos](docs/METODOLOGIA_Y_BENCHMARK.md)
- [Resultados y límites de interpretación](docs/RESULTADOS_LIMITACIONES.md)
- [Cotejo de ideas Fase 3](docs/FASE3_COTEJO_IDEAS.md) — 12 ideas probadas contra los datos reales
- [Decisiones arquitectónicas (ADRs)](docs/adr/)
- [Cómo contribuir](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)
