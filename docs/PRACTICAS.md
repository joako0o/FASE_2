# Prácticas del repositorio

Guía de mejores prácticas de **documentación y código limpio**, investigada de la
literatura y aplicada a este proyecto. Tiene dos partes: el marco teórico con sus
fuentes, y la auditoría concreta de este repositorio, con un checklist para que
cualquier cambio nuevo respete las convenciones.

## Marco teórico

### 1. Documentación: separar por necesidad del lector (Diátaxis)

El marco [Diátaxis](https://diataxis.fr/) separa la documentación en cuatro tipos,
porque atienden necessidades distintas y mezclarlos en un mismo documento
hospeda al lector:

| Tipo | Pregunta del lector | Ejemplo en este proyecto |
|---|---|---|
| **Tutorial** | "Enséñame desde cero" | `README.md` — sección *Uso*: setup, tests, regeneración |
| **Guía** | "¿Cómo hago X?" | `CONTRIBUTING.md`, `Makefile` targets |
| **Referencia** | "¿Qué existe?" | `docs/CODEBOOK.md`, `docs/METODOLOGIA_Y_BENCHMARK.md`, `data/README.md` |
| **Explicación** | "¿Por qué es así?" | `docs/RESULTADOS_LIMITACIONES.md`, ADRs, este documento |

Consecuencia concreta: el README es un **índice**, no un manual. Si una sección
supera una pantalla, se mueve a `docs/` y queda una línea puntera. La documentación
que puede falsificarse con un commit vive junto al código; lo que vive de una decisión
viva en ADRs.

### 2. README como índice, no como manual

El README debe conseguir a un desconocido una copia que funcione y luego apuntar
al resto ([README-driven development](https://tompreston.io/2010/06/18/readme-driven-development/)).
Incluye: qué es, requisitos, instalación, uso, estado, links. Cada subcarpeta
con contenido suficiente tiene su propio `README.md`.

### 3. Decisiones: ADRs (Architecture Decision Records)

Un ADR es un documento **inmutable** que captura una decisión arquitectónica
significativa: contexto, opciones consideradas, decisión y consecuencias
([Nygard, "Documenting Architecture Decisions"](https://adr.github.io/adr/)).
Se guardan en `docs/adr/`, numerados, y **no se editan**: si una decisión se
reemplaza, se escribe un ADR nuevo que supera al anterior. Evita re-debatir lo
ya decidido seis meses después.

### 4. Changelog y CONTRIBUTING

- **CHANGELOG** sigue [Keep a Changelog](https://keepachangelog.com/): una entrada
  por versión, agrupada en *Added, Changed, Deprecated, Removed, Fixed, Security*.
  Un commit es un paso; una entrada es una diferencia notable para un lector.
- **CONTRIBUTING** dice cómo proponer un cambio: setup, branch, estilo, qué
  verificará CI y qué significa *terminado*.

### 5. Código limpio: PEP 8, docstrings, type hints, funciones pequeñas

Reglas de estilo y estructura del código Python ([PEP 8](https://peps.python.org/pep-0008/),
[PEP 257](https://peps.python.org/pep-0257/)):

- 4 espacios de indentación, líneas a <= 79-99 caracteres, `snake_case` para
  funciones y variables, `PascalCase` para clases.
- **Docstrings** en todos los módulos, funciones públicas, clases y métodos.
  Explicación breve (impositiva) de qué hace, argumentos y retorno.
- **Type hints** en las firmas: hacen el código auto-documentado y permiten
  chequeo estático (`mypy`/`pyright`).
- **Funciones pequeñas** con un único propósito; nombres que digan qué hacen;
  evitar variables globales; recursos con `with`; excepciones específicas.
- **Comentarios explican el *por qué*, no el *qué***. Si el código necesita
  comentarios para explicar qué hace, probablemente necesita refactor.

### 6. Reproducibilidad: entorno, datos inmutables, outputs generados

Principios del [Cookiecutter Data Science](https://drivendata.github.io/cookiecutter-data-science/)
y guías de investigación reproducible:

- **Raw data sagrado**: los datos originales (`data/corpus_*.csv`) nunca se
  modifican; todo transformación produce un archivo nuevo.
- **Entorno fijado**: `requirements.txt` con versiones pinned; el
  `Makefile` estandariza la instalación.
- **Outputs generados, no editados a mano**: tablas, JSON y el paquete
  `datos_web/` son producto de scripts; el `manifest.json` registra SHA-256 para
  detectar cambios.
- **Scripts con rutas relativas** (`Path(__file__).resolve().parents[1]`), nunca
  rutas absolutas hardcodeadas.

### 7. Tests

Tests automatizados que verifiquen integridad de datos, métricas y regeneración.
En este proyecto: `tests/test_proyecto_esencial.py` cubre inventario, hashes,
entrenamiento, benchmark, clasificación, NMF, votos, radar y el paquete web.
Ejecutarlos siempre antes de afirmar que un cambio es válido.

## Auditoría aplicada a este repositorio

| Práctica | Estado | Acción tomada |
|---|---|---|
| README como índice con setup y uso | ✅ Ya cumplido | Añadidos links a los nuevos documentos |
| README por subcarpeta | ✅ `data/`, `datos_web/` | Añadido `docs/README.md` y `scripts/README.md` |
| Diátaxis: documentos separados por tipo | ✅ Estructura | `docs/README.md` clasifica por tipo |
| ADRs para decisiones | ❌ Faltaba | Creado `docs/adr/` con 3 ADRs |
| CHANGELOG | ❌ Faltaba | Creado `CHANGELOG.md` (Keep a Changelog) |
| CONTRIBUTING | ❌ Faltaba | Creado `CONTRIBUTING.md` |
| Makefile para comandos estandarizados | ❌ Faltaba | Creado `Makefile` |
| Docstrings en todos los scripts | ⚠️ Scripts viejos con docstrings parciales | `cotejo_fase3.py` refactorizado con docstrings, type hints y funciones pequeñas |
| Lineas <= 99 chars | ⚠️ `analisis_resultados.py` tiene líneas largas en blokes de texto | Documentado; no se toca el script grande (requiere refactor propio) |
| Rutas relativas | ✅ Ya cumplido | — |
| Datos inmutables + manifest | ✅ Ya cumplido | Manifest regenerado con los nuevos archivos |
| Tests | ✅ Ya cumplido | Actualizado el inventario para el nuevo set |

## Checklist para futuros cambios

Antes de abrir un PR, verificar:

- [ ] El README sigue siendo un índice: nada supera una pantalla, links correctos.
- [ ] Documentación nueva clasificada por tipo: referencia, explicación o guía.
- [ ] Decisiones arquitectónicas importantes tienen un ADR nuevo en `docs/adr/`.
- [ ] Se añadió un `CHANGELOG.md` entrada si el cambio es notable para un lector.
- [ ] Los scripts tienen docstrings, type hints y líneas <= 99 chars.
- [ ] Ruta relativa (`Path(__file__)...`), no absoluta.
- [ ] `make test` pasa (tests de inventario, integridad, métricas y web).
- [ ] Manifiestos de SHA-256 actualizados (`data/manifest.json`).
- [ ] No se editó a mano ningún output generado; se regeneró con el script.
- [ ] Datos originales (`data/corpus_*.csv`) sin tocar.

## Fuentes

- Diátaxis — https://diataxis.fr/
- PEP 8 — https://peps.python.org/pep-0008/
- PEP 257 — https://peps.python.org/pep-0257/
- Cookiecutter Data Science — https://drivendata.github.io/cookiecutter-data-science/
- ADR (Nygard) — https://adr.github.io/adr/
- Keep a Changelog — https://keepachangelog.com/
- Lee, *Ten simple rules for documenting scientific software* — https://doi.org/10.1371/journal.pcbi.1005849
- Documentación que vive junto al código — https://transformpipe.com/blog/documentation-that-lives-in-the-repo
- README, Write Me! (UC Davis) — https://ucdavisdatalab.github.io/workshop_how-to-data-documentation/
