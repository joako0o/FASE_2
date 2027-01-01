# ADR-003: Cotejo de ideas antes de la Fase 3 (página de resultados)

- **Fecha**: 2027-01-01
- **Estado**: Aceptado

## Contexto

La Fase 3 del proyecto es una página web de resultados. Antes de construirla,
se investigó trabajos top del estilo (FOMC *Trillion Dollar Words*, Colombia
BanRep, ECB, Gorodnichenko, Hawkometer, MacroMicro, monetary.live,
scrollytelling) y salieron 12 ideas posibles. La pregunta: cuáles apoyan los
datos reales del proyecto, y cuáles son especulativa o pertenecen a una Fase
posterior.

## Opciones consideradas

- **Implementar directamente** la página con las tablas ya publicadas.
- **Cotejo empírico primero**: probar cada idea con un cálculo reproducible
  (`scripts/cotejo_fase3.py`) antes de decidir su presencia en la página.

## Decisión

Hacer el **cotejo empírico primero**. Resultado: 6 ideas con valor alto/muy alto
y esfuerzo bajo-medio se adoptan para la página (índice -10/+10 con TPM overlay,
heatmap 6 ejes, citas rationale, incertidumbre visible, Consejo vs consejeros,
banner de prevalencia); las ideas restantes se documentan como metodología o
Fase 4 (sentence splitting, BERTopic, diccionario baseline). El cotejo vive en
`docs/FASE3_COTEJO_IDEAS.md` y se reproduce con `python scripts/cotejo_fase3.py`.

## Consecuencias

- **Positivas**: la página se basa en señales validadas contra los datos, no
  en intuición; se evitan implementaciones de alto esfuerzo con valor incierto.
- **Negativas**: añade un paso y un script antes del frontend.
- **Notas**: el cotejo usa solo la stdlib; no re-entrena ni altera los datos
  publicados.
