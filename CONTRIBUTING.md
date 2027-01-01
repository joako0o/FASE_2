# Contribuir

Gracias por querer mejorar el proyecto. Esta guía dice cómo proponer un cambio
sin romper la integridad del repositorio.

## Entorno

- Python >= 3.10 (type hints con `X | None` y `list[dict]`).
- Dependencias fijadas en `requirements.txt`. Usa un entorno virtual:

```bash
make install      # o: python -m venv .venv && pip install -r requirements.txt
```

## Pruebas

Todo el proyecto se verifica con `make test` (equivalente a
`python -m unittest discover -s tests`). Los tests cubren:

- **Inventario**: scripts, tests y docs esperados (evitar archivos sueltos).
- **Integridad**: SHA-256 de activos esenciales contra `data/manifest.json`.
- **Metrícas**: entrenamiento, gold, benchmark, clasificación, NMF, votos,
  radar y regeneración del paquete `datos_web/`.

**Un commit no es válido si `make test` no pasa.**

## Código

- **Estilo**: PEP 8. Líneas <= 99 caracteres, `snake_case`, 4 espacios.
- **Docstrings** en todos los módulos, funciones públicas y clases; type hints
  en todas las firmas.
- **Ruta relativa** para archivos: `Path(__file__).resolve().parents[1]`, nunca
  absoluta.
- **No tocar** `data/corpus_bcch_2005_2015.csv` (raw sagrado) y no editar
  manualmente ningún output generado: tablas, JSON o `datos_web/` se regeneran
  con los scripts de `scripts/`.
- **Comments** explican el *por qué*, no el *qué*.

## Documentación

- **README** es un índice. Si una sección supera una pantalla, muévela a
  `docs/` y deja una línea puntera.
- Documentación nueva se clasifica por tipo (Diátaxis): **referencia** (qué
  existe), **explicación** (por qué), **guía** (cómo hacer algo). El índice
  vive en `docs/README.md`.
- **Decisiones arquitectónicas significativas** → ADR nuevo en
  `docs/adr/ADR-XXX-<titulo>.md` (contexto, opciones, decisión, consecuencias).
  No editar ADRs aceptados; si se reemplaza, escribe uno nuevo que supere al
  anterior.
- **Cambios notables** → añade una entrada a `CHANGELOG.md` (Keep a Changelog).

## Flujo de trabajo

1. Branch de `main` con nombre descriptivo.
2. Implementa + tests + docs en el mismo PR.
3. Verifica `make test`.
4. Abre PR. La revisión verifica: tests pasan, docstrings, checklist de
   `docs/PRACTICAS.md`, y que los manifiestos (`data/manifest.json`) estén
   actualizados si se añadieron activos.
