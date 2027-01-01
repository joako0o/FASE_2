# Documentación

Documentación del proyecto, organizada por necesidad del lector (marco Diátaxis).
El README de la raíz es la entrada: explica qué es el proyecto, cómo se construye
y cómo se reproduce. Esta carpeta contiene lo que ya no cabe en un README.

## Índice

### Explicaciones (por qué)

- [Prácticas del repositorio](PRACTICAS.md) — mejores prácticas de documentación y
  código limpio, con la auditoría aplicada a este proyecto y el checklist a seguir.
- [Resultados y límites de interpretación](RESULTADOS_LIMITACIONES.md) — alcance de
  las métricas y lo que no se puede inferir de ellas.
- [Cotejo de ideas Fase 3](FASE3_COTEJO_IDEAS.md) — 12 ideas de trabajos top probadas
  contra los datos, con números reproducibles.

### Referencia (qué existe)

- [Criterios de etiquetado](CODEBOOK.md) — definición formal de hawkish, dovish y neutral.
- [Método y benchmark](METODOLOGIA_Y_BENCHMARK.md) — pipeline W+C+600, fórmulas,
  benchmark de 14 modelos y análisis factorial.
- [Análisis descriptivo](../resultados/analisis_descriptivo/) — tablas publicadas,
  índices, acuerdos, votos, tópicos NMF y radar temático.
- [Paquete para scrollytelling](../datos_web/README.md) — JSON generados y qué debe
  cargar primero el frontend.

### Decisiones (ADRs)

Los [ADRs](adr/) registran decisiones arquitectónicas significativas: contexto,
opciones, decisión y consecuencias. Se escriben una vez y no se editan: si una
decisión se reemplaza, se escribe un ADR nuevo que la supera.

- [ADR-001: modelo formal W+C+600](adr/ADR-001-modelo-wc600.md)
- [ADR-002: segmentación NMF K=14](adr/ADR-002-nmf-k14.md)
- [ADR-003: cotejo de ideas antes de la Fase 3](adr/ADR-003-cotejo-fase3.md)

### Guías (cómo)

- [Contribuir](../CONTRIBUTING.md) — setup, branch, estilo, pruebas y revisión de PR.
- [Changelog](../CHANGELOG.md) — cambios notables por versión.
- [Makefile](../Makefile) — comandos estandarizados para instalar, probar y regenerar.
