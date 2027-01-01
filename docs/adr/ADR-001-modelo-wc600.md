# ADR-001: Modelo formal W+C+600

- **Fecha**: 2027-01-01
- **Estado**: Aceptado
- **Supersede**: (ninguna; primera versión documentada)

## Contexto

El proyecto clasifica la postura monetaria (hawkish/dovish/neutral) de 9.725
intervenciones del Banco Central de Chile (2005–2015). Se evaluaron 14 modelos
(benchmark en `data/benchmark_modelos.json`), desde diccionarios y baselines hasta
regresión logística con TF-IDF de palabras y caracteres, con y sin 600 anotaciones
adicionales. La elección afecta todo downstream: predicciones publicadas,
análisis descriptivo, métricas y el paquete web.

## Opciones consideradas

- **C+89** (baseline anterior): accuracy 0,7759 / macro-F1 0,6299 en la evaluación
  ciega agrupada.
- **C+600** (sin n-gramas de caracteres): accuracy pareccida a W+C+600, pero el
  análisis factorial no descarta que sea igualmente parsimonioso.
- **W+C+600** (TF-IDF de palabras + caracteres, 600 anotaciones, regresión
  logística en dos etapas, ensamble de 5 miembros): accuracy 0,8562 / macro-F1
  0,7463, F1-HD 0,6632.
- **MrBERT-es+600 y BETO+600** (transformers en español): ejecutados en el
  benchmark pero rechazados por overhead y por no superar W+C+600 en este
  conjunto de datos.

## Decisión

Adoptar **W+C+600** como modelo formal vigente. La mejora principal proviene de
las 600 anotaciones adicionales (análisis factorial: +0,0702 de accuracy); el
aporte de los n-gramas de caracteres es pequeño e incierto (intervalo que incluye
cero, P(Δ>0)=0,83). C+600 se mantendrá como alternativa parsimoniosa documentada,
no como modelo formal.

## Consecuencias

- **Positivas**: mejor precisión en el gold; 5 miembros persistidos
  (`modelos/wc600/`) permiten re-generar predicciones sin reentrenar;
  documentación de la mejora factorial disponible.
- **Negativas**: modelo más pesado que C+600; las probabilidades no están
  calibradas y deben explicitarse como *no calibradas* en cualquier uso.
- **Notas**: el gold es una muestra enriquecida, no de prevalencia natural. Las
  métricas del gold no representan la precisión real sobre el corpus (ver
  `docs/RESULTADOS_LIMITACIONES.md`).
