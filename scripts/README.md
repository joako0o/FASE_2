# Scripts

Scripts del proyecto. Todos usan rutas relativas, docstrings y solo las
dependencias fijadas en `requirements.txt` (excepto `cotejo_fase3.py`, que usa
solo la stdlib).

| Script | Qué hace | Orden |
|---|---|---|
| `modelo_final.py` | Entrena y persiste los 5 miembros de W+C+600; `verificar()` comprueba integridad. | 1 |
| `analisis_resultados.py` | Une corpus, entrenamiento, gold y predicciones; genera el análisis descriptivo (índices, acuerdos, votos, NMF, radar). | 2 |
| `preparar_datos_web.py` | Genera el paquete `datos_web/` (JSON) para el frontend. | 3 |
| `cotejo_fase3.py` | Cotejo reproducible de las 12 ideas Fase 3 (solo stdlib). No toca datos. | - |

Ejecución típica:

```bash
make install
python scripts/modelo_final.py        # entrenar (solo si se reentrena)
python scripts/analisis_resultados.py # análisis descriptivo
python scripts/preparar_datos_web.py  # datos_web/
python scripts/cotejo_fase3.py        # cotejo Fase 3
```

**No editar a mano** los outputs generados (`resultados/`, `datos_web/`): se
regeneran con los scripts y sus manifiestos (`manifest.json`) registran
SHA-256.
