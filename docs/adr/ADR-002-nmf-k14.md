# ADR-002: Segmentación temática NMF K=14

- **Fecha**: 2027-01-01
- **Estado**: Aceptado

## Contexto

El proyecto necesita describir de qué temas hablan los participantes. Las
etiquetas humanas de tópico existen pero solo cubren 13 categorías; se usa un
modelo no supervisado (NMF sobre TF-IDF de oraciones) para descubrir la
estructura del texto. La elección de K (número de tópicos) y del agrupamiento
define los 6 ejes de radar temático y el heatmap stance×tema.

## Opciones consideradas

- **K=6**: probado (`segmentacion_nmf_k6_topicos.csv`). Mezcla tres ejes
  económicos con estructura documental y decisión; concentración excesiva.
  **Descartado como principal.**
- **K=10–24**: evaluados por prevalencia máxima y diversidad top-10.
- **K=14**: balance óptimo entre precisión y diversidad. Tópicos
  auditables por nombre (`auditoria_nombres_topicos_nmf.csv`, 4 con confianza
  *media*). Coherencia mínima 0,974.
- **BERTopic (embeddings + UMAP + HDBSCAN)**: requiere modelos adicionales y
  carga de dependencias; ganancia incierta para este universo y extra de
  requiriemientos. **Descartado por ahora.**

## Decisión

Usar **NMF K=14 sobre TF-IDF de oraciones** (57.452 oraciones >= 80 caracteres)
para la segmentación temática, agrupada en **6 ejes** (actividad, laboral,
inflación, externo/commodities, tipo de cambio, tasas). Excluir como *ejes*
los tópicos estructurales (04/06/07/11), la decissión común (05) y el de
magnitudes pb (14), por ser circulares, heterogéneos o ambiguos como
especialización.

## Consecuencias

- **Positivas**: K=14 es reproducible, auditable y se integra con los 6 ejes
  radar; los nombres son interpretables.
- **Negativas**: los tópicos no supervisados pueden mezclar contenido
  (entropía media 0,575); la agrupación en 6 ejes es una interpretación, no
  una verdad léxica.
- **Notas**: los tópicos no usan etiquetas humanas; su validación es
  indirecta (contraste con nombres humanos y coherencia).
