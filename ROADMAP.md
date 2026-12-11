# Roadmap de features — pubia

Backlog vivo del marketplace y del plugin `pubia`. Cada entrada se registra aquí cuando surge la idea y se marca cuando se implementa. No es el roadmap de una novela: es el del propio producto.

Estados: `propuesta` → `aceptada` → `implementada` (con versión y commit) / `descartada` (con motivo).

| # | Feature | Skill(s) | Estado | Añadida | Versión |
|---|---------|----------|--------|---------|---------|
| F-01 | Lectura del manuscrito desde la carpeta de sincronización de Scrivener (RTF, TXT, MD) con orden del binder y huella SHA-256 | pubia-revisa | **implementada** | 2026-11-09 | 0.2.0 |
| F-02 | `.docx` anotado con comentarios OOXML reales al margen y correcciones en rojo tachado, construido desde el texto extraído y nunca desde prosa reescrita | pubia-revisa | **implementada** | 2026-11-09 | 0.2.0 |
| F-03 | Biblia de la novela en Markdown: personajes, cronología, lugares, tramas, léxico, con cada hecho acompañado de su capítulo | pubia-biblia | **implementada** | 2026-11-09 | 0.2.0 |
| F-04 | Ciclo de decisiones: lo que el autor rechaza se convierte en regla permanente y no se vuelve a marcar | pubia-decisiones | **implementada** | 2026-11-09 | 0.2.0 |
| F-05 | Auditoría transversal de la obra completa: cronología, estado de información, cabos sueltos, derivas de nombres y de habla | pubia-continuidad | **implementada** | 2026-11-09 | 0.2.0 |
| F-06 | Doctrina de corrección conservadora: principio rector, umbral del rojo y del azul, oralidad que no se normaliza | pubia-revisa | **implementada** | 2026-11-09 | 0.2.0 |
| F-07 | Variedad del español y tratamiento: caza la fuga de `vosotros` donde la novela pide `ustedes`, con sus falsos positivos | pubia-revisa, pubia-setup | **implementada** | 2026-11-09 | 0.2.0 |
| F-08 | Guardarraíl por código: el generador rechaza una corrección en rojo cuya categoría sea una preferencia de estilo | pubia-revisa | **implementada** | 2026-11-09 | 0.2.0 |
| F-09 | Protocolo de investigación con fuentes y etiqueta del hallazgo (comprobado / incertidumbre / plausible / licencia) | pubia-revisa | **implementada** | 2026-11-09 | 0.2.0 |
| F-10 | Impresión como lector al final del `.docx`, declarada ajena a la corrección | pubia-revisa | **implementada** | 2026-11-09 | 0.2.0 |
| F-11 | La época es propiedad de la escena y no de la novela: `epocas` como lista y vigencia por hallazgo | pubia-revisa, pubia-biblia | **implementada** | 2026-11-09 | 0.2.0 |
| F-12 | Diagrama autónomo del funcionamiento del marketplace en `docs/` | marketplace | **implementada** | 2026-11-10 | 0.2.1 |
| F-13 | Versión global, CI de validación y release idempotente por `VERSION` | marketplace | **implementada** | 2026-11-10 | 0.2.1 |
| F-14 | Notas de release con lo que rompe primero, portadas de aidd-marketplace, y comprobación de versión en los dos sentidos | marketplace | **implementada** | 2026-11-10 | 0.2.1 |
| F-15 | `pubia publica`: subir el `.docx` a Drive convertido, para leer la revisión fuera del escritorio o pasarla a un corrector humano | marketplace | propuesta | 2026-11-09 | — |
| F-16 | Informe HTML de la revisión como alternativa al `.docx`, con aceptar/rechazar por marca y sin salir de la máquina | pubia-revisa | propuesta | 2026-11-09 | — |
| F-17 | Investigación compartida entre novelas de la misma época mediante `investigacion_compartida`: se lee siempre junto a la biblia, se filtra por vigencia y `pubia setup` la crea sin pisar la de otra novela | pubia-revisa, pubia-setup | **implementada** | 2026-11-10 | 0.3.0 |
| F-18 | Diagrama del ciclo en Mermaid dentro del `README.md`, versionado junto al código | marketplace | **implementada** | 2026-11-10 | 0.2.2 |
| F-19 | Guardarraíl por nivel como lista permitida: en rojo (correcciones y supresiones) solo categorías objetivas y cruciales; nada opcional en azul; la preferencia de vocabulario (`lexico`), solo en violeta | pubia-revisa | **implementada** | 2026-11-14 | 0.3.0 |
| F-20 | Filtro de documento fiable: un número casa con el prefijo del binder (`7` no es `17`) y un texto no prolonga números (`cap 1` no es `cap 12`) | pubia-revisa | **implementada** | 2026-11-14 | 0.3.0 |
| F-21 | `--tolerante` omite solo las marcas que fallan, las lista y numera sin huecos | pubia-revisa | **implementada** | 2026-11-14 | 0.3.0 |
| F-22 | La carpeta de sincronización de Scrivener se da una vez en `pubia setup` y es la fuente estándar (`--config pubia.json`, con su `Draft/`); sin `Draft/` el lector se para | todas | **implementada** | 2026-11-14 | 0.3.0 |
| F-23 | Contexto a la medida de la pregunta: biblia selectiva por `Grep`, preguntas puntuales sin revisión completa, novelas largas por tramos con la biblia en disco como memoria | pubia-revisa, pubia-biblia, pubia-continuidad | **implementada** | 2026-11-14 | 0.3.0 |
| F-24 | Tercer nivel, violeta: sugerencias opcionales (cacofonía, repetición cercana, redacción, ritmo, la palabra que suena mejor) con subrayado punteado y propuesta entre corchetes; dejarlas tal cual es «descartada», no un rechazo | pubia-revisa, pubia-decisiones | **implementada** | 2026-11-14 | 0.3.0 |
| F-25 | La biblia al día antes de revisar: `pubia revisa cap N` absorbe lo que falta antes de N (pregunta si pasa de ~30 000 palabras) y `pubia decisiones` absorbe N ya corregido; `estado_biblia.py` dice qué falta | pubia-revisa, pubia-biblia, pubia-decisiones, pubia-continuidad | **implementada** | 2026-11-21 | 0.3.1 |
| F-26 | Una revisión nueva no repite las sugerencias violetas que el autor ya descartó mientras el pasaje siga igual; las decisiones dichas en el chat quedan en `decisiones.json` (`--decision`) | pubia-revisa, pubia-decisiones | **implementada** | 2026-11-21 | 0.3.1 |
| F-27 | Huella por documento en la extracción: lo que hace posible la biblia incremental (antes solo había una huella global) | pubia-revisa, pubia-biblia | **implementada** | 2026-11-21 | 0.3.1 |
| F-28 | Puntuación con pasada propia y repertorio de preposiciones y conjunciones (rojo lo normativo, violeta lo que evita releer, nada lo que es variedad o estilo); categoría `conjuncion` | pubia-revisa | **implementada** | 2026-11-24 | 0.3.2 |
| F-29 | Reiteración narrativa: ideas o datos que ya se contaron, en el capítulo o en capítulos anteriores, como sugerencia violeta que cita dónde se dijo antes; la biblia guarda «Lo que el lector ya sabe» y `pubia continuidad` las reúne entre capítulos | pubia-revisa, pubia-biblia, pubia-continuidad | **implementada** | 2026-11-27 | 0.3.3 |
| F-30 | Sobreexplicación: explicar lo que ya se mostró o el lector puede deducir, como sugerencia violeta. Con la reiteración, se señalan todas: sin tope ni recuento | pubia-revisa | **implementada** | 2026-11-27 | 0.3.3 |
| F-31 | Número de párrafo en el margen izquierdo del `.docx`, pequeño y gris: es el `id` de la fuente, el mismo de la columna «Párr.» de la tabla final; `--sin-numeros` lo quita | pubia-revisa | **implementada** | 2026-11-28 | 0.3.4 |
| F-32 | Revisiones sin límite y bien atadas: cada `vN` guarda su propia fuente, `comparar_versiones.py` dice qué párrafos tocó el autor y la ronda siguiente los revisa como texto nuevo; lo rechazado no vuelve nunca y lo pendiente vuelve con `previa` | pubia-revisa, pubia-decisiones | **implementada** | 2026-11-29 | 0.3.5 |
| F-33 | `leer_decisiones` toma la fuente de la revisión de su sidecar y se niega a deducir contra un texto con otra huella | pubia-decisiones | **implementada** | 2026-11-29 | 0.3.5 |
| F-34 | La coma entre oraciones yuxtapuestas no es un error: la norma admite coma, punto y coma o punto, y elige el autor. `anota_docx.py` rechaza el canje en rojo, el punto y coma deja de proponerse por defecto y avisa si un capítulo se llena de ellas | pubia-revisa, pubia-biblia | **implementada** | 2026-12-11 | 0.3.6 |
| F-35 | Cuarto nivel, naranja: recomendaciones para lo que la norma deja elegir pero afecta a la lectura (`puntuacion`, `grafia`, `sentido`, `gramatica`), con subrayado ondulado y propuesta entre corchetes. Entre el azul que obliga a detenerse y el violeta que solo sugiere; dejarla tal cual es «descartada», no un rechazo | pubia-revisa, pubia-decisiones, pubia-biblia | **implementada** | 2026-12-11 | 0.4.0 |
