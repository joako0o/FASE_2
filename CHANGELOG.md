# Changelog

Este archivo documenta los cambios notables del proyecto, siguiendo
[Keep a Changelog](https://keepachangelog.com/es/1.1.0/). La versión se refiere
al estado del repositorio analítico.

## [Unreleased]

### Added

- `docs/README.md`: índice de documentación organizado por tipo (Diátaxis).
- `docs/PRACTICAS.md`: guía de mejores prácticas de documentación y código limpio,
  con la auditoría aplicada al repositorio y checklist para futuros cambios.
- `docs/adr/`: 3 ADRs (W+C+600, NMF K=14, cotejo de ideas Fase 3).
- `CONTRIBUTING.md`: flujo, estilo y checklist para contribuyentes.
- `CHANGELOG.md`: registro de cambios por versión.
- `Makefile`: comandos estandarizados (`install`, `test`, `cotejo`, `web`).
- `scripts/README.md`: qué hace cada script y el orden de ejecución.
- `scripts/cotejo_fase3.py`: cotejo reproducible de las 12 ideas Fase 3
  (docstrings, type hints, stdlib únicamente).

### Changed

- `scripts/cotejo_fase3.py`: refactor de estilo (docstrings, type hints,
  funciones pequeñas, líneas <= 99 chars) sin alterar la salida numérica.
- `tests/test_proyecto_esencial.py`: inventario actualizado para el nuevo set
  de scripts y docs.
- `README.md`: nueva sección de documentación y links a los nuevos documentos.
- `data/manifest.json`: SHA-256 regenerados para activos esenciales.

## [v1.0] - 2027-01-01

### Added

- Corpus canónico: 9.725 intervenciones, 132 reuniones (2005–2015).
- Modelo W+C+600: TF-IDF de palabras y caracteres, regresión logística en dos
  etapas, ensamble de 5 miembros; 5 miembros persistidos en `modelos/wc600/`.
- Evaluación ciega: gold de 300 intervenciones (299 evaluables); accuracy 0,8562,
  macro-F1 0,7463, F1-HD 0,6632.
- Benchmark de 14 modelos y análisis factorial (+600 anotaciones).
- Clasificación publicada: 9.725 predicciones con probabilidades y ensamble.
- Análisis descriptivo: índices, acuerdos, votos, NMF K=14, radar de 6 ejes,
  vocabulario por actor.
- Paquete `datos_web/` generado por `preparar_datos_web.py` para scrollytelling.
- Documentación: CODEBOOK, METODOLOGIA_Y_BENCHMARK, RESULTADOS_LIMITACIONES.
- Pruebas de integridad (`tests/test_proyecto_esencial.py`).
