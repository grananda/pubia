# Formato del JSON de marcas

Contrato entre la skill (que decide qué marcar) y `anota_docx.py` (que lo pinta).
El cuerpo del `.docx` se construye con el texto de `*.fuente.json`; aquí solo se
dice **dónde** y **qué** anotar.

```json
{
  "meta": {
    "novela": "Almenara",
    "autor": "Nombre del autor",
    "capitulo": "Capítulo 12 — El regreso",
    "revision": "v1",
    "fecha": "2026-11-09",
    "revisor": "pubia",
    "notas": "Primera pasada contra la biblia v3. Faltan las escenas del telégrafo."
  },
  "marcas": [
    {
      "parrafo": 4,
      "tipo": "correccion",
      "buscar": "dió",
      "ocurrencia": 1,
      "propuesta": "dio",
      "categoria": "tilde",
      "nota": "Monosílabo: sin tilde desde 1959."
    },
    {
      "parrafo": 4,
      "tipo": "supresion",
      "buscar": "el ",
      "ocurrencia": 2,
      "categoria": "omision",
      "nota": "Artículo duplicado: «en el el almacén»."
    },
    {
      "parrafo": 4,
      "tipo": "sugerencia",
      "buscar": ", pero el pueblo no se había movido ni un dedo",
      "categoria": "redaccion",
      "nota": "Repite con otras palabras la idea de la frase anterior."
    },
    {
      "parrafo": 5,
      "tipo": "sugerencia",
      "buscar": "la lana la lavaba",
      "propuesta": "lavaba la lana",
      "categoria": "cacofonia",
      "nota": "Tropieza al leerlo en voz alta."
    },
    {
      "parrafo": 4,
      "tipo": "recomendacion",
      "buscar": "no quedaba nadie en la plaza; el pueblo entero se había encerrado",
      "propuesta": "no quedaba nadie en la plaza. El pueblo entero se había encerrado",
      "categoria": "puntuacion",
      "nota": "Dos oraciones completas y la frase ya lleva tres comas: la norma admite el punto y coma y el punto, y con punto se lee de una pasada."
    },
    {
      "parrafo": 6,
      "tipo": "recomendacion",
      "buscar": "setiembre",
      "propuesta": "septiembre",
      "categoria": "grafia",
      "nota": "Las dos son correctas, pero el cap. 4 escribe «septiembre». Elige una y la anoto como grafía canónica."
    },
    {
      "parrafo": 2,
      "tipo": "comentario",
      "buscar": "El caballo relinchó",
      "categoria": "continuidad",
      "texto": "En el cap. 4 este animal es una yegua llamada Brisa."
    },
    {
      "parrafo": 7,
      "tipo": "comentario",
      "categoria": "claridad",
      "texto": "No queda claro si «él» es Tomás o el mayordomo: los dos acaban de hablar."
    }
  ]
}
```

## Campos

| Campo | Obligatorio | Significado |
|---|---|---|
| `parrafo` | sí | `id` del párrafo en `*.fuente.json`. |
| `tipo` | sí | `correccion` o `supresion` (rojo), `comentario` (azul), `recomendacion` (naranja) o `sugerencia` (violeta). |
| `buscar` | sí en `correccion` y `supresion`; opcional en el resto | Fragmento **literal** del párrafo. Sin `buscar`, un comentario, una recomendación o una sugerencia anclan el párrafo entero (y entonces no pintan el fragmento: solo dejan la nota). |
| `ocurrencia` | no (1) | Cuál de las apariciones de `buscar` en ese párrafo. |
| `propuesta` | sí en `correccion`; opcional en `recomendacion` y `sugerencia` | Texto que sustituye a `buscar`. En una recomendación o una sugerencia aparece entre corchetes tras el fragmento, como opción. |
| `categoria` | sí | Ver taxonomía. Sale en el comentario y en la tabla resumen. |
| `nota` | sí en `recomendacion` y `sugerencia`; opcional en el resto | El por qué. En una corrección o supresión genera además un comentario al margen; en una recomendación o una sugerencia **es** el comentario. |
| `texto` | sí en `comentario` | El comentario. Es lo que leerá el autor en el margen de Word. |
| `previa` | no | Si la marca vuelve de una ronda anterior, cuál: `"v1#7"`. No se pinta; pasa al sidecar y a `decisiones.json` para seguir el hilo entre rondas. |
| `replica` | no | Solo con `previa`: el argumento con el que pubia rebate, una vez, el rechazo del autor a esa marca. Se añade al comentario como «Réplica a tu «no» en v1#7: …». Si la marca previa ya fue una réplica, `anota_docx.py` la rechaza: la última palabra es del autor. |

## Taxonomía

**Correcciones (rojo, en línea). Solo lo objetivo:**
`ortografia`, `tilde`, `puntuacion`, `tipografia`, `gramatica`, `concordancia`,
`verbo`, `preposicion`, `conjuncion` (*y/e*, *o/u*, *sino/si no*, correlaciones),
`dialogo`, `numero`, `tratamiento` (fuga de *vosotros*
donde la variedad pide *ustedes*), `nombre` (grafía de un nombre, rango o
referente ya establecido), `omision` (palabra omitida o duplicada), `paronimo`
(*infligir/infringir*).

`lexico` **no es categoría de rojo**: cambiar una palabra por otra mejor es una
preferencia, y las preferencias van en violeta, como sugerencia opcional.

`puntuacion` en rojo es solo lo normativo. El script rechaza una corrección cuyo
único cambio sea canjear entre sí coma, punto y coma y punto (*esposo, sabía* →
*esposo; sabía*), y rechaza cualquier corrección que introduzca un punto y coma
que no estuviera: la norma admite los tres entre oraciones yuxtapuestas, así que
elige el autor. Si la frase es larga y obliga a releer, va como `recomendacion`
de `puntuacion`, en naranja. Se exceptúa la puntuación de diálogo, donde la raya
`—` manda y sí es normativa.

**Comentarios (azul, margen o cuerpo). Umbral alto, exigen detenerse:**
`continuidad`, `cronologia`, `personaje`, `trama`, `historia` (anacronismo o
inexactitud **comprobada**), `incertidumbre` (las fuentes no concluyen),
`verosimilitud` (plausible no demostrable), `ambiguedad`, `claridad`, `logica`,
`punto-de-vista`, `voz`, `duda`.

**Recomendaciones (naranja). Lo que la norma deja elegir pero afecta a la lectura:**
`puntuacion` (coma, punto y coma o punto donde la norma admite los tres),
`grafia` (variante admitida que la novela usa de dos maneras), `sentido` (correcta,
pero a primera lectura dice otra cosa) y `gramatica` (construcción tolerada pero
censurada, o con dos concordancias válidas). Necesitan `nota`: que la norma admite
las dos y por qué una se lee mejor. El fragmento va en naranja con subrayado
**ondulado** —el rojo tacha y el violeta puntea, así que el nivel se distingue sin
depender del color— y la propuesta, si la hay, entre corchetes.

**Sugerencias (violeta). Opcionales, el autor las toma o las deja:**
`cacofonia`, `repeticion` (misma palabra muy cerca, sin función retórica),
`redaccion`, `ritmo`, `lexico` (una palabra que sonaría mejor o sería más precisa;
nunca sobre oralidad, dialecto ni léxico de la novela), `reiteracion` (una idea o un
dato que ya se contó; la `nota` dice dónde) y `sobreexplicacion` (explicar lo que ya
se mostró; la `nota` dice qué y dónde). Estas dos últimas se señalan todas: no tienen
tope. El fragmento va en violeta con subrayado punteado, la
propuesta (si la hay) entre corchetes, y la `nota` al margen. Una categoría de
sugerencia en un `comentario` se rechaza: lo opcional no va en azul.

Una `supresion` también es rojo, así que usa **la misma lista cerrada** que una
`correccion`: se borra una palabra duplicada (`omision`), una coma normativamente
incorrecta (`puntuacion`). Borrar una frase porque sobra es criterio: va como
`sugerencia` de `redaccion`, y el autor decide.

El script lo comprueba en los cuatro niveles: una marca con una categoría que no es
de su nivel —o inventada— no se pinta. Por defecto aborta; con `--tolerante` la
omite y la lista.

En los comentarios de investigación, abrir el texto con la etiqueta del hallazgo:
`COMPROBADO:`, `INCERTIDUMBRE REAL:`, `PLAUSIBLE NO DEMOSTRABLE:`. Una
`LICENCIA NARRATIVA` no se comenta.

## Reglas que evitan el 90% de los fallos del script

1. `buscar` debe ser **literal**: el mismo texto, con sus tildes, comillas y rayas, copiado del párrafo de `*.fuente.json`. Si lo reescribes, no ancla.
2. Dos correcciones del mismo párrafo **no pueden solaparse**. Si vas a suprimir una frase, no corrijas una falta dentro de ella: desaparece con la frase.
3. Un comentario sí puede abarcar una corrección: su anclaje se ensancha solo si hace falta (el script avisa).
4. El `id` de párrafo es el de la fuente, no el número de párrafo del capítulo en Scrivener.
5. La numeración `#n` de las marcas la pone el script por posición en el texto; no la escribas tú.

## Impresión como lector

No es una marca. Va en su propio fichero y se pasa con `--impresion`; el script
la añade como última sección del `.docx`, titulada «Impresión como lector» y
marcada como ajena a la corrección. Texto corrido, con `- ` para listas cortas.

## Modos de comentario

`--comentarios margen` (por defecto) genera comentarios reales de Word, anclados
al fragmento, con la etiqueta en el color de su nivel. `inline` los escribe en el
cuerpo, en cursiva y cuerpo menor, con el formato `COMENTARIO #n CATEGORIA — sobre
«frase exacta»: explicación` en el color de su nivel y con su etiqueta
(`CORRECCIÓN`, `SUPRESIÓN`, `COMENTARIO`, `RECOMENDACIÓN` o `SUGERENCIA`).
`ambos` hace las dos cosas. La tipografía por defecto es Times New Roman 11.

Cada párrafo de texto lleva su número en el margen izquierdo, pequeño y en gris:
es el `id` de `*.fuente.json`, el mismo que `parrafo` en las marcas y que la columna
«Párr.» de la tabla final, para que el autor pueda decir «el párrafo 42». Títulos y
separadores no se numeran. `--sin-numeros` los quita.

## Convención de nombres

```
revisiones/
  cap-12/
    cap-12-v1.fuente.json     <- texto canónico sobre el que se hizo la v1 (no se regenera)
    cap-12-v1.puntuacion.json <- candidatos del comprobador de puntuación y rayas
    cap-12-v1.marcas.json     <- esta pasada
    cap-12-v1.docx            <- entregable para el autor
    cap-12-v1.impresion.md    <- impresión como lector (entra en el .docx)
    cap-12-v1.resumen.md      <- tabla de marcas en texto, para pubia-decisiones
    cap-12-v1.resueltas.json  <- marcas ancladas y numeradas (lo lee pubia-decisiones)
    cap-12-v1.decisiones.json <- qué hizo el autor con cada marca (pubia-decisiones)
    cap-12-v2.fuente.json     <- el capítulo ya corregido, extraído para la v2
    cap-12-v2.cambios.json    <- qué párrafos tocó el autor desde la v1
    cap-12-v2.marcas.json     <- la siguiente pasada, sin tocar la v1
    …                         <- y así sin límite: v3, v4…
```
