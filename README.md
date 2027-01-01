# PUBIA

[![Validate](https://github.com/grananda/pubia/actions/workflows/validate.yml/badge.svg)](https://github.com/grananda/pubia/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-informational.svg)](LICENSE)

Marketplace de Claude Code para **corregir novela escrita en Scrivener sin que nadie
toque el manuscrito**.

El autor escribe en Scrivener. PUBIA lee el capítulo, lo cruza con la memoria de la
novela y devuelve un `.docx` de sugerencias.

**Principio rector: no escribir por el autor.** Tres niveles, de más a menos
imperativo:

- **Rojo**, en línea: solo lo crucial y objetivo —ortografía, gramática,
  concordancia de género y número, rayas y puntuación de diálogo, formas verbales,
  fuga de tratamiento, grafía de un nombre ya establecido—.
- **Azul**, como **comentarios reales de Word al margen** y con umbral alto: lo que
  obliga a detenerse —continuidad, inexactitud histórica o médica **comprobada**,
  ambigüedad real, lógica narrativa, cambio involuntario de caracterización—.
- **Violeta**, sugerencias **opcionales** que el autor toma o deja: cacofonías,
  repeticiones muy cercanas, redacción que obliga a releer, ritmo, la palabra que
  sonaría mejor. Y, señaladas **todas** para que el autor las evalúe al final, la
  **reiteración** (ideas o datos que ya se contaron, en el capítulo o antes) y la
  **sobreexplicación** (explicar lo que ya se ha mostrado).

Lo que hace la voz del autor —oralidad, dialecto, léxico regional e inventado, la
imagen deliberada— no se marca en ningún color. El documento cierra con una sección de **impresión como lector**, que no
forma parte de la corrección.

Las correcciones las teclea el autor en Scrivener. PUBIA no escribe nunca en el
manuscrito.

---

## El ciclo

```mermaid
flowchart TD
    S["Scrivener<br/>escribes el capítulo"]
    D["Novela-sync/Draft/<br/>un fichero por escena"]
    L["leer_manuscrito.py<br/>texto canónico + huella"]
    R["pubia revisa<br/>diez pasadas"]
    I["Investigación con fuentes<br/>primero fecha la escena"]
    A["anota_docx.py"]
    X["cap-12-vN.docx<br/>rojo en línea; azul, naranja y violeta<br/>al margen; impresión como lector"]
    C["Corriges a mano en Scrivener"]
    BI["pubia biblia"]
    B["biblia/<br/>personajes · cronología · lugares · tramas<br/>léxico · investigación · decisiones"]
    DE["pubia decisiones"]

    S -->|"sincronizas"| D
    D -->|"PUBIA solo lee"| L
    L --> R
    L --> BI
    BI -->|"hechos nuevos, con su capítulo"| B
    B -->|"canon y continuidad"| R
    I --> R
    R -->|"marcas.json + impresion.md"| A
    A --> X
    X -->|"lo lees y decides marca por marca"| C
    C -->|"tecleas tú las correcciones"| S
    C --> DE
    DE -->|"lo rechazado no vuelve a marcarse"| B
    DE -->|"siguiente ronda, sin límite:<br/>lo que tocaste, como texto nuevo"| R

    classDef tuyo stroke-width:3px
    classDef memoria stroke:#1F4E79,stroke-width:2px
    class S,C tuyo
    class B,BI,DE memoria
```

Trazo grueso, lo que haces tú. En azul, el bucle de memoria: es lo que permite revisar
el capítulo 31 contra lo que estableció el 4. **La única flecha que entra en Scrivener
sale de tus manos**, y eso es estructural: no hay otra vía de escritura hacia el
manuscrito.

Y de vez en cuando, antes de enseñar el borrador a alguien:

```
pubia continuidad    ->  auditoría de toda la novela: cronología, quién sabe qué,
                         cabos sueltos, derivas de nombres, anacronismos
```

## Las skills

| Skill | Comando | Qué hace |
|---|---|---|
| `pubia-setup` | `pubia setup` | Prepara la carpeta de la novela, escribe `pubia.json` y explica cómo activar la sincronización con carpeta externa de Scrivener. |
| `pubia-biblia` | `pubia biblia` | Construye y mantiene `biblia/`: la memoria de la novela (personajes, cronología, lugares, tramas, léxico, decisiones). Incremental por huella de cada documento. |
| `pubia-revisa` | `pubia revisa cap 12` · `pubia revisa pendientes` | El corrector. Nueve pasadas (variedad y tratamiento, ortografía, puntuación, gramática con preposiciones y conjunciones, continuidad, historia investigada con fuentes, narrativa, lectura en voz alta, reiteración y sobreexplicación), un `.docx` de sugerencias y la impresión como lector. |
| `pubia-continuidad` | `pubia continuidad` | Auditoría transversal de la obra completa. Informe en Markdown, priorizado, con citas. |
| `pubia-decisiones` | `pubia decisiones cap 12` | Cierra cada ronda: registra lo que el autor rechazó para no volver a marcarlo y absorbe en la biblia el capítulo ya corregido. |

## Instalación

```
/plugin marketplace add grananda/pubia
/plugin install pubia@pubia
```

O desde una copia local del repo:

```
/plugin marketplace add ~/Git/pubia
/plugin install pubia@pubia
```

Requisitos: `uv` en el PATH. Los scripts declaran sus propias dependencias
(`python-docx`, `striprtf`) y las resuelven al ejecutarse; no se instala nada global.

## El diagrama detallado

Arriba está el ciclo en Mermaid, que GitHub dibuja solo. `docs/ciclo-pubia.html` va más
allá: el ciclo completo de
una revisión, la regla de los cuatro niveles, y por qué la época es una propiedad de la
escena y no de la novela, con las tres figuras en SVG. Es un fichero autónomo: se abre en
el navegador sin servidor.

## Primeros pasos con una novela

```
cd ~/novelas/Almenara          # la carpeta de trabajo de la novela, no este repo
pubia setup                    # pregunta la ruta de sincronización y crea la estructura
pubia biblia                   # lee lo que ya está escrito y construye la memoria
pubia revisa cap 12            # primera revisión
# corriges en Scrivener, sincronizas
pubia decisiones cap 12        # cierra la v1: qué aceptaste, qué rechazaste
pubia revisa cap 12            # v2: el capítulo entero otra vez, y con lupa lo que tocaste
```

No hay número máximo de revisiones: v2, v3, v12, las que pida el capítulo. Cada ronda guarda
su propio texto de partida, compara con la anterior párrafo a párrafo y revisa como texto nuevo
lo que corregiste, que es donde suele aparecer el error siguiente. Lo que rechazaste no vuelve
en ninguna ronda; lo que sigue sin resolver vuelve con su número de la ronda en que salió
(`previa: v1#7`). Un capítulo queda limpio cuando una ronda no deja nada en rojo ni en azul.

Estructura que queda en la carpeta de la novela:

```
pubia.json                      configuración (ruta de sync, variedad, épocas)
biblia/                         la memoria: Markdown, versionable, editable a mano
  00-indice.md  personajes.md  cronologia.md  lugares.md
  tramas.md     lexico-y-estilo.md  investigacion.md
  decisiones.md contradicciones.md
revisiones/
  cap-12/
    cap-12-v1.fuente.json       texto canónico extraído del manuscrito (uno por revisión)
    cap-12-v1.marcas.json       lo que se marca y por qué
    cap-12-v1.impresion.md      la impresión como lector (va dentro del .docx)
    cap-12-v1.docx              el entregable
    cap-12-v1.resueltas.json    marcas ancladas y numeradas (lo lee pubia-decisiones)
    cap-12-v1.resumen.md        la tabla de marcas en texto
```

## Garantías

- **Nunca sobrescribe.** PUBIA solo escribe en `biblia/` y `revisiones/`. La carpeta
  de sincronización de Scrivener y el manuscrito son de solo lectura, y la
  sincronización de Scrivener nunca re-importa nada de PUBIA.
- **El cuerpo del `.docx` es el manuscrito literal.** Se construye a partir del texto
  extraído, no de texto reescrito por el modelo: la revisión no puede alterar la prosa
  ni por accidente.
- **Cuatro niveles, y cada uno con su lista cerrada de categorías.** Rojo solo para el
  error objetivo y crucial; azul para lo que obliga a detenerse, con su motivo y solo si
  cruza el umbral; **naranja** para lo que la norma deja elegir pero afecta a la lectura
  (la puntuación opcional entre oraciones, una grafía admitida que la novela usa de dos
  maneras, una frase correcta que a primera lectura dice otra cosa); violeta para lo
  opcional, sin insistir. El generador rechaza la marca que se sale de su nivel: un canje
  de coma por punto y coma en rojo, por ejemplo, donde la norma deja elegir al autor.
  La voz del autor, el dialecto, la oralidad, el léxico regional e inventado y el
  lenguaje duro que es caracterización histórica no son faltas y no se comentan en
  ningún nivel.
- **Respeta la variedad del español.** `variedad` en `pubia.json` y las reglas de
  `biblia/lexico-y-estilo.md` mandan: el corrector caza la fuga de *vosotros* donde la
  novela pide *ustedes*, y nunca normaliza hacia el castellano peninsular.
- **Investiga antes de afirmar un anacronismo**, cita la fuente y distingue comprobado,
  incertidumbre real, plausible no demostrable y licencia narrativa.
- **La época es de la escena, no de la novela.** `epocas` en `pubia.json` es una lista:
  una novela puede cruzar varios períodos, y cada hallazgo de `biblia/investigacion.md`
  se guarda con su **vigencia**, los años para los que vale. Si una escena no se puede
  fechar, el corrector pregunta en vez de afirmar. Lo verificado puede compartirse entre
  novelas de la misma época con `investigacion_compartida`.
- **Lo rechazado no vuelve.** `biblia/decisiones.md` es una entrada obligatoria del
  corrector, en todas las rondas.
- **Revisiones sin límite, bien atadas.** Cada `vN` guarda el texto sobre el que se hizo;
  la siguiente sabe qué párrafos tocaste y lo pendiente vuelve con su origen (`v1#7`).

## Cómo funciona por dentro

Scripts deterministas, para que el modelo decida *qué* marcar y no *cómo* pintarlo ni qué ha cambiado:

- `leer_manuscrito.py` — lee `.rtf` (Scrivener), `.txt` y `.md`, de un fichero o de la
  carpeta de sincronización completa (respeta el orden del binder, ignora `Notes/` y
  `Trash/`), y emite un JSON de párrafos numerados con su huella SHA-256.
  `--filtro 7` elige el documento por su número del binder (no el 17 ni el 70) y
  `--config pubia.json` toma de ahí la carpeta de sincronización (`scrivener_sync`, la
  fuente estándar, con su `Draft/`) y `modo_parrafos`.
- `anota_docx.py` — recibe ese JSON y el JSON de marcas y construye el `.docx` con
  comentarios OOXML reales (`w:commentRangeStart` / `w:comments`), correcciones en rojo
  tachado más propuesta en negrita, recomendaciones en naranja con subrayado ondulado y
  sugerencias en violeta con subrayado punteado —el nivel se distingue sin depender del
  color— con su propuesta entre corchetes, portada con recuento por categoría, tabla resumen y
  la sección final de impresión como lector. Es estricto: si un anclaje no resuelve,
  dos correcciones se solapan o una marca usa una categoría que no es de su nivel (criterio
  o preferencia en rojo, algo opcional en azul, una categoría inventada en cualquiera), no escribe
  nada y dice cuál falla. Opciones:
  `--comentarios margen|inline|ambos` (el modo `inline` reproduce el formato
  `COMENTARIO #n — sobre «frase exacta»: explicación` en cursiva dentro del cuerpo, en el
  color de su nivel), `--tipografia` / `--cuerpo` (por defecto Times New Roman 11) y
  `--sin-numeros` (por defecto, cada párrafo lleva su número gris en el margen).
- `revisar_puntuacion.py` — comprobador mecánico de puntuación y rayas de diálogo: raya
  mal escrita o espaciada, raya de cierre que sobra, signo antes de la raya, inciso que no
  es de habla sin puntuar el parlamento, signos de apertura, espacios, puntos suspensivos,
  comillas, conectores y vocativos sin coma. Da candidatos con su anclaje listo; cada uno
  se marca en rojo o se descarta con motivo. Es un suelo: la pasada de puntuación sigue
  leyendo frase a frase lo que una regla no ve.
- `estado_revisiones.py` — qué capítulos no se han revisado nunca, cuáles cambiaron desde
  su última ronda, cuáles siguen abiertos o con rojos sin resolver y cuáles están cerrados.
- `comparar_versiones.py` — empareja los párrafos de dos rondas de un capítulo y dice cuáles
  modificó, añadió o borró el autor (o `SIN CAMBIOS`, si no ha sincronizado).
- `leer_decisiones.py` — cruza las marcas de una ronda con la columna *Decisión*, con lo
  dicho en el chat y con el manuscrito corregido; toma del sidecar el texto de esa ronda y
  se niega a deducir contra otro.
- `estado_biblia.py` — qué documentos le faltan a la biblia (nuevos o cambiados), por la
  huella de cada uno, y cuánto pesan.

El formato de las marcas está documentado en
`plugins/pubia/skills/pubia-revisa/references/formato-marcas.md`, y los criterios de
corrección en `references/criterios-correccion.md`.

## Versiones y releases

Mismo sistema que [`aidd-marketplace`](https://github.com/grananda/aidd-marketplace), para
que los dos repos se publiquen igual.

El marketplace tiene una **versión global** en el fichero `VERSION` de la raíz. No
sustituye a la versión de `plugins/pubia/.claude-plugin/plugin.json` —esa es la que marca
qué reinstala el usuario— ni a la `metadata.version` de cada `SKILL.md`: agrupa un
conjunto de cambios en algo publicable.

**Para publicar**: sube `VERSION` en la misma PR que cambia lo que sea. Al mergear a
`main`, `release.yml` comprueba si existe la etiqueta `v<VERSION>` y, si no existe, valida,
crea la etiqueta y publica el release. La puerta es la etiqueta y no la rama, así que el
workflow es idempotente: puedes mergear varias PR sin tocar `VERSION` y no pasa nada, y
re-ejecutarlo no duplica releases.

Las notas las genera `release_notes.py` comparando contra la etiqueta anterior, en orden
de lo que más urge leer: **Atención al actualizar** (versiones mayores y commits marcados
con `!`), **Novedades** (entradas de `ROADMAP.md` que pasan a implementada), las tablas de
**qué plugins y qué skills cambian de versión**, los **skills que ya no están donde
estaban** y, plegados, los commits. Quien instala quiere saber dos cosas —si algo se rompe
y si tiene que reinstalar—, y ambas van antes que el detalle.

**Olvidarse de subir una versión** es el fallo evidente de tenerlas manuales, así que
`validate.yml` lo comprueba **en los dos sentidos** en cada PR:

| Sentido | Qué pasa si falta |
|---|---|
| `plugin.json` sube pero `VERSION` no | El release saldría sin reflejar el cambio, o no saldría |
| Hay ficheros del plugin modificados y la misma versión | El silencioso: Claude Code cree que la copia instalada está al día, así que el cambio **nunca llega al usuario** |

Ya instalado, el usuario actualiza con `/plugin marketplace update pubia`.

El backlog del propio producto vive en [`ROADMAP.md`](ROADMAP.md), con los estados
`propuesta` → `aceptada` → `implementada` / `descartada`. Es de donde salen las
**Novedades** de cada release, así que marcar una entrada como implementada es parte de
cerrar la feature, no papeleo aparte.

## Desarrollo

La CI (`.github/workflows/validate.yml`) corre en cada PR y en cada push a `main`.
Los mismos scripts se pueden lanzar en local:

```
python3 .github/scripts/check_manifests.py   # marketplace.json y plugin.json coherentes
python3 .github/scripts/check_skills.py      # frontmatter de los 5 skills, con el límite de 1024
python3 .github/scripts/check_rutas.py       # las rutas que los skills nombran resuelven
python3 .github/scripts/check_pipeline.py    # extremo a extremo de los 7 scripts (necesita las deps)
python3 .github/scripts/check_html.py        # cierre y SVG de los HTML de docs/
python3 .github/scripts/check_mojibake.py    # codificación y caracteres invisibles
```

El de pipeline es el que importa: monta un capítulo de prueba en un directorio temporal,
genera el `.docx`, comprueba que lleva comentarios OOXML reales, que el rojo tachado
aparece, el violeta punteado, los números de párrafo y las viñetas de la impresión como
lector, la lectura de la columna *Decisión* rellenada en Word, la deducción de decisiones
entre rondas y la comparación de versiones, y además verifica
que el generador **se niega** a trabajar con un anclaje que no resuelve, con dos
correcciones solapadas, con una preferencia de estilo marcada en rojo, con un punto y coma
introducido en rojo donde la norma deja elegir al autor o con una categoría de un nivel
usada en otro.

El release (`.github/workflows/release.yml`) se dispara solo cuando `VERSION` sube a un
número que todavía no tiene etiqueta, así que es idempotente.

## Estado

Plugin `pubia` en la versión 0.4.4 (marketplace en `VERSION`). La 0.2.0 incorporó la
doctrina de corrección conservadora: principio rector, umbrales de rojo y azul,
variedades del español y tratamiento, oralidad que no se normaliza, protocolo de
investigación con fuentes e impresión como lector. La 0.3.0 la afina y la hace
cumplir en el código: tres niveles (rojo solo para lo crucial, azul para lo que obliga
a detenerse y violeta para las sugerencias opcionales), cada uno con su lista cerrada
de categorías; el filtro de capítulo ya no confunde el 1 con el 12; la carpeta de
sincronización se da una vez y es la fuente estándar; la investigación compartida se
lee además de escribirse; y el contexto se carga a la medida de la pregunta, con las
novelas largas por tramos. La 0.3.1 mantiene la biblia al día sola: antes de revisar un
capítulo absorbe lo anterior que falte (y pregunta si es mucho), al cerrar las decisiones
absorbe el capítulo ya corregido, y una revisión nueva no repite las sugerencias que ya
descartaste. La 0.3.2 da pasada propia a la puntuación, las preposiciones y las
conjunciones; la 0.3.3 señala, todas, la reiteración narrativa y la sobreexplicación; la
0.3.4 numera los párrafos al margen del `.docx`; y la 0.3.5 hace las revisiones ilimitadas y
encadenadas: cada ronda guarda su texto, compara con la anterior y revisa como nuevo lo que
corregiste. La 0.3.6 afina la reiteración: el tema del capítulo no lo es mientras aporte
algo, y en el diálogo solo se marca lo que se repite para el lector. La 0.3.7 pone la
puntuación y las rayas de diálogo donde les corresponde: rojo sin cuota ni orden, un
comprobador mecánico cuyos candidatos se resuelven todos, la coma entre oraciones como
falta salvo convención declarada, y un estado de revisiones que dice qué capítulos faltan
en vez de darlos por limpios de memoria. La 0.3.8 deja los dos puntos como último recurso: se propone
coma, punto y coma o punto, y los dos puntos solo donde la norma los exige.
La 0.4.0 corrige el único criterio de la 0.3.7 que iba demasiado lejos: la coma entre
oraciones yuxtapuestas **no** es falta, porque la norma admite coma, punto y coma o punto
y ahí elige el autor; el punto y coma deja de proponerse por defecto. Y a la vez le da su
sitio propio con un cuarto nivel, el **naranja**, para lo que la norma deja elegir pero
afecta a la lectura —puntuación opcional, grafía admitida usada de dos maneras, una frase
que a primera lectura dice otra cosa, una construcción tolerada pero censurada—, entre el
azul que obliga a detenerse y el violeta que solo sugiere. La 0.4.1 pesa todos los gerundios
con una escala fija (especificativo y posterioridad clara, rojo; posterioridad que se lee
como consecuencia, naranja; el resto, nada), pone las comillas que tocan según el idioma
—latinas en español, inglesas en inglés— y trata el apóstrofo de las elisiones (*pa’l*)
como convención que fija el autor. La 0.4.2 da a las sugerencias violetas una sola ronda por
pasaje: en las siguientes solo se buscan en lo que has tocado, para que no vuelvan cosas
nuevas sobre un texto que no ha cambiado (salvo que lo pidas). La 0.4.3 deja que pubia rebata, una vez y con
argumentos comprobables, un rechazo tuyo cuando sus razones pesan más; si mantienes tu
decisión, la última palabra es tuya y la marca no vuelve. La 0.4.4 juzga el gerundio de
posterioridad como la RAE: por el tiempo entre las dos acciones. Inmediato (*salió dando un
portazo*), se admite; lejano (*siendo hallado dos semanas después*), rojo.

Probado de extremo a extremo con dos capítulos de prueba, uno peninsular y uno de
variedad puertorriqueña: extracción desde carpeta de sincronización (RTF y TXT),
generación del `.docx` con comentarios reales y en modo inline, sección de impresión
como lector, detección de anclajes inválidos y solapes, y lectura de vuelta de las
decisiones del autor desde la columna *Decisión* y desde el manuscrito ya corregido.

## Licencia

MIT. Ver [LICENSE](LICENSE).
