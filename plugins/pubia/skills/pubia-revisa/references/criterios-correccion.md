# Criterios de corrección (novela, español)

## Principio rector

**No escribir por el autor.**

No sustituir una elección literaria válida por una formulación más convencional
solo porque sea más frecuente, más neutra o más natural para quien revisa. La
rareza, la intensidad, la metáfora, la personificación, la sinestesia, la
oralidad, la hipérbole o la desviación deliberada de una colocación habitual
**no son un problema por sí mismas**.

Antes de cuestionar una frase, leerla dentro del párrafo, del capítulo, de la
caracterización del personaje y de la continuidad de la novela.

## Los cuatro niveles

Se decide en este orden, y se para en el primer sí:

**Rojo** (corrección directa en el texto): solo lo **crucial y objetivo**. Si una
gramática, el diccionario o un hecho ya establecido en la novela resuelven la
duda, es rojo: ortografía, gramática, concordancia de género y número, rayas y
puntuación de diálogo mal puestas, formas verbales, tratamiento. Si hace falta
criterio, no lo es. Y tampoco lo es aquello en lo que la norma admite más de una
opción: la coma entre oraciones yuxtapuestas es la primera de esas (apartado 3).

El rojo **no compite** con lo demás: no tiene cuota, no se ordena por importancia
y no se le aplica el umbral del azul ni del violeta. Todo error rojo que se ve se
marca, cada vez que aparece. La puntuación **normativa** y las rayas de diálogo son
rojo por norma: no son «detalles menores» que se mencionan al final del informe.
Lo que esto no hace es ensanchar el rojo: lo que la norma deja a elección del autor
—la coma entre dos oraciones yuxtapuestas, el signo que también valdría— no es
error, así que no es rojo aunque aparezca en una pasada de puntuación. Su sitio es
el naranja (apartado 9).

**Azul** (comentario al margen): umbral alto. Solo cuando hay una razón concreta
para que el autor **se detenga** en ese pasaje: continuidad, inexactitud
comprobada, ambigüedad real, lógica narrativa. No llenar el documento de
advertencias del tipo «puede funcionar si es deliberado»: si funciona
razonablemente en su contexto, no se comenta.

**Naranja** (recomendación): ni error ni capricho. Lo que la norma **deja
elegir** —o admite de dos maneras— pero toca la ortografía o el sentido de la
frase: la puntuación opcional entre dos oraciones, una grafía admitida que la
novela usa de dos maneras, una frase correcta que a primera lectura dice otra
cosa. Decide el autor, igual que en el violeta, pero decide sobre cómo se lee,
no sobre cómo suena. Ver apartado 9.

**Violeta** (sugerencia opcional): lo que el autor puede querer tocar o no:
cacofonías, la misma palabra muy cerca sin función retórica, una frase que obliga
a releer, un ritmo que tropieza, **una palabra que sonaría mejor o sería más
precisa**. Se dice por qué, se ofrece una propuesta mínima, y se acepta sin
discusión que el autor la deje. Ver apartado 10.

**Nada**: lo que hace la voz del autor. La oralidad y el dialecto, el léxico
regional e inventado, la rareza deliberada, la metáfora o la imagen atrevida, el
lenguaje duro que es caracterización, y lo que ya está en `biblia/decisiones.md`.
**No se marca en ningún color**, tampoco como sugerencia: «sonar mejor» a costa de
eso es normalizar.

---

## 1. Variedad del español y tratamiento

La variedad está en `pubia.json` (`variedad`, p. ej. `es-PR`) y sus reglas en
`biblia/lexico-y-estilo.md`. **No se corrige hacia el castellano peninsular.**

### Fuga de «vosotros» donde corresponde «ustedes` → rojo (`tratamiento`)

En diálogos de variedades americanas, barrer sistemáticamente:

- *vosotros*, *os*, *vuestro/vuestra/vuestros/vuestras*;
- *sois, estáis, tenéis, podéis, habéis, queréis, sabéis, venís, decís, hacéis*;
- imperativos de 2.ª del plural: *mirad, sujetad, tensad, encerradlo, venid, callad*.

Sustituir por la forma americana solo **en diálogo** y solo cuando sea realmente
segunda persona del plural.

**Falsos positivos que no hay que tocar:**

- Primera persona del plural: *dejásemos, fuésemos, hiciéramos, salgamos*.
- Subjuntivos y pretéritos que acaban igual por casualidad: *dejéis* sí, *dejamos* no.
- Narrador que no es un personaje, si la novela lo ha fijado en otra norma.
- Personajes peninsulares en una novela americana (un militar llegado de Madrid):
  su *vosotros* es caracterización, no error. Comprobar en la biblia quién es quién.

### La variedad también cambia con el tiempo

En una novela que abarca varias épocas, el habla no es la misma en todas. En el
caso puertorriqueño, la frontera de 1898 es la más marcada: los anglicismos
(*parquear*, *bildin*, *mister*, *lonchar*, los nombres de instituciones
estadounidenses) son **verosímiles después de la ocupación y anacrónicos antes**.
Lo mismo al revés: formas y tratamientos del XIX que se pierden en el XX.

Antes de marcar un préstamo o una forma como impropia, comprobar la fecha de la
escena. Y si el mismo personaje atraviesa las dos épocas, su habla puede cambiar
a propósito: eso es caracterización, y se anota en la biblia, no se corrige.

### Otras variedades

- **Voseo** (*vos tenés, decime*): si la biblia lo declara, es canon.
- **Léxico regional**: *batey, mi'jo, chavos, guagua, jíbaro, bohío*. No se
  sustituyen por sinónimos peninsulares ni se marcan como localismos.
- **Tipografía**: raya `—` para el diálogo por defecto, pero manda lo que diga
  `biblia/lexico-y-estilo.md`.
- **Comillas, según el idioma del texto**: en español, latinas `« »` en primer
  nivel, inglesas `“ ”` dentro de ellas y simples `‘ ’` en el tercero; en inglés,
  `“ ”` y, dentro, `‘ ’`, nunca latinas. Las rectas (`"`) no son tipográficas en
  ninguno. Unas comillas que no son las del idioma son rojo (`tipografia`), con
  la propuesta ya cambiada; lo que está citado en otra lengua dentro de un texto
  español lleva igualmente las latinas.

## 2. Oralidad y dialecto: no normalizar

Las reducciones fonéticas y las formas de caracterización **no se corrigen**:

> quedao · condenao · pasao · cuidao · quemao · onde / ónde · mi'jo / mi'ja ·
> pa / pá / pa' · to / toa · usté · verdá · pue' · na' · ni'o ·
> el artículo ante nombre propio (*la Tomasa*) · aspiraciones y elisiones ·
> cualquier forma recogida en `biblia/lexico-y-estilo.md`

Solo se comenta una de estas formas si hay **inconsistencia interna relevante**
(el mismo personaje dice *quedao* en el cap. 3 y *quedado* en el 9 sin motivo) o
si parece de verdad un error mecánico y no una elección de voz. Y entonces es
azul, no rojo.

Cuando aparezca una forma oral nueva, no marcarla: anotarla para que
`pubia biblia` la recoja como canon.

**El apóstrofo de las elisiones** (*pa'*, *na'*, *pa’l río*, *mi’jo*) es una
convención de la novela, no una falta: la Ortografía académica lo admite para
reflejar la pronunciación, también entre dos palabras (*pa’l*), y también admite
escribir sin él (*pal*). Lo decide el autor y se fija en
`biblia/lexico-y-estilo.md` (con apóstrofo o sin él, y si el apóstrofo es el
tipográfico `’`):

- Fijada: lo que se aparta es rojo (`tipografia`), forma a forma.
- Sin fijar: no se corrige; si la novela la escribe de dos maneras, naranja
  (`grafia`) una vez, con dónde está la otra, para que el autor la fije. Nunca se
  pregunta capítulo a capítulo lo que ya preguntó un informe anterior.

---

## 3. Rojo: correcciones directas

- Ortografía y tildes (incluidas las diacríticas: *sólo* → *solo*, *éste* → *este*).
- Errores tipográficos y palabras omitidas o duplicadas por accidente.
- Concordancia de género, número y persona.
- **Puntuación** normativa cuando hay error claro, incluida la de los diálogos
  (repertorio abajo).
- **Preposiciones**: régimen inequívocamente incorrecto, preposición que falta o
  sobra (repertorio abajo).
- **Conjunciones**: forma, elección y correlación erróneas (repertorio abajo).
- Tiempos y formas verbales erróneas (*había dió* → *había dado*, *si tendría*).
- Parónimos confundidos (*infligir/infringir*, *adoptar/adaptar*).
- Fuga de tratamiento (apartado 1).
- Inconsistencias **objetivas** de nombres, rangos o referentes ya establecidos:
  la grafía de un nombre, un cargo que cambia sin motivo, un referente imposible.

Nunca en rojo: una mejora estilística discutible, un sinónimo que suena mejor,
una frase reordenada (todo eso, si acaso, es violeta), una metáfora «arreglada»
(eso no es nada).

### Repertorio ortográfico y gramatical habitual

**Tildes**: monosílabos sin tilde (*dio, vio, fue, fui, vi, di, ti, fe*);
interrogativos y exclamativos sí, incluso indirectos (*no sé **qué** quiere*);
*aun* / *aún*; verbo + enclítico (*dámelo, dígaselo*); mayúsculas con tilde.

**Pares confundidos**: *hay/ahí/ay · echo/hecho · haya/halla/aya · vaya/valla/baya ·
también/tan bien · sino/si no · porque/porqué/por que/por qué · conque/con que ·
demás/de más · sobre todo/sobretodo · asimismo/así mismo · a ver/haber · ha/a/ah ·
e/he · aparte/a parte · entorno/en torno · adonde/a donde*.

**Diálogo**: raya `—` (U+2014), no guion ni semirraya; sin espacio tras la raya de
apertura (`—No vendrá`); la raya del inciso separada del parlamento por un espacio
y pegada al inciso (`—Ya voy —dijo`); verbo de habla en minúscula; la raya de
cierre solo si el personaje sigue hablando, nunca al final del párrafo
(`—Ya voy —dijo.`, no `—dijo—.`); con verbo de habla, la puntuación del parlamento
va después de la raya de cierre (`—No vendrá —dijo—. Nunca lo hace.`,
`—Pues —dijo—, no sé.`), nunca antes (`—dijo.—`, `—Pues, —dijo—`); si el inciso no
es de habla, el parlamento se cierra antes con su punto y el inciso va en
mayúscula (`—No vendrá. —Cerró la puerta.`; no `—Febriles —Stuart salió`). En la
narración, el inciso con raya se cierra siempre, también ante el punto final
(`llegó tarde —como siempre—.`).

`revisar_puntuacion.py` encuentra los candidatos mecánicos de todo esto y de la
puntuación general. Cada candidato se marca o se descarta con su motivo; ninguno
se queda sin veredicto.

**Puntuación.** Se revisa frase a frase, en su propia pasada: es donde más
errores se escapan cuando se lee por el sentido. La pasada busca el error
normativo, no ocasiones de repuntuar: donde la norma admite más de una opción,
elige el autor.

- Rojo:
  - Coma entre sujeto y verbo (*Los peones del cafetal, se fueron*), y entre verbo
    y complemento directo.
  - Vocativo sin coma (*Ven aquí Marta* → *Ven aquí, Marta*), también en diálogo.
  - Inciso abierto y no cerrado: la coma, la raya o el paréntesis de cierre que
    falta (*Tomás, el mayordomo dio la orden* cuando el mayordomo es el inciso).
  - Coma tras un conector que la pide (*sin embargo, no obstante, es decir, por
    tanto, por último*) y delante de *pero, aunque, sino* cuando unen oraciones.
  - Signos de apertura que faltan (*Vendrás?* → *¿Vendrás?*) y apertura y cierre
    que no casan.
  - Puntos suspensivos: tres, ni dos ni cuatro; sin punto añadido detrás.
  - Punto tras comillas, paréntesis o raya de cierre, no antes (*«no».*); sin
    punto tras signos de interrogación o exclamación.
  - Mayúscula indebida tras punto y coma, o tras dos puntos salvo cita o
    encabezamiento; minúscula tras punto.
- **Nunca rojo: la coma entre oraciones yuxtapuestas.** La *Ortografía* de la
  RAE (2010) admite coma, punto y coma o punto entre dos oraciones completas muy
  ligadas, sobre todo si son breves: *No confiaba en su esposo, sabía que nunca
  actuaría*. Canjear esa coma por punto y coma es una preferencia, no una
  corrección: el *comma splice* es una falta del inglés, no del español.
  `anota_docx.py` rechaza el canje en rojo y dice por qué: su sitio, cuando lo
  tiene, es el naranja. Tampoco es falta la enumeración de oraciones breves y
  paralelas (*Llegó, miró, se fue*).
- **El punto y coma no se propone por defecto.** Solo cuando la frase es larga
  **y** lleva comas dentro **y** obliga a releer; y entonces en naranja
  (`puntuacion`), con el motivo. Si con un punto basta, se propone el punto: el
  punto y coma acumulado vuelve el ritmo del capítulo más cortado y formal de lo
  que el autor escribió. Dos o tres recomendaciones así por capítulo es el techo
  razonable; si salen muchas más, lo que falla es el umbral, no el texto.
- **Los dos puntos no son preferentes.** Cuando haya que proponer un signo, se
  elige el punto o el punto y coma (o la coma), nunca los dos puntos por defecto:
  - Una coma o un punto y coma correctos **no se cambian** por dos puntos, ni en
    rojo ni como recomendación o sugerencia, aunque los dos puntos también valieran.
  - Cuando una coma de verdad no basta —no la yuxtaposición, que es elección del
    autor: ver arriba—, la propuesta es el punto o el punto y coma.
  - Los dos puntos solo se proponen cuando la norma los exige y nada más vale: tras
    un anuncio explícito de enumeración (*los siguientes, estos tres*), ante la cita
    literal en estilo directo sin raya, tras el saludo de una carta.
  - Los dos puntos que ya escribió el autor no se tocan si son correctos; sí se
    corrige lo normativo que los rodea (mayúscula indebida detrás).
- Naranja (`puntuacion`), solo si dificulta la lectura: esa frase larga con comas
  dentro; una coma opcional cuya ausencia cambia el sentido a primera vista (y no
  se proponen dos puntos). Violeta (`redaccion`) queda para la frase torpe, no
  para la puntuación que la norma deja elegir.
- Nada: la puntuación como estilo. Una frase larga encadenada con *y* o con comas,
  la yuxtaposición, el polisíndeton, la enumeración breve, el punto que corta en
  seco, la ausencia de comas **opcionales**: si el texto se entiende y es coherente
  en el autor, es voz. Lo normativo no es estilo: la coma que falta en un vocativo
  o que sobra entre sujeto y verbo se marca aunque el autor lo haga siempre, hasta
  que lo declare como convención.

**Preposiciones.** Rojo cuando el régimen es inequívocamente incorrecto o la
preposición falta o sobra:

- Régimen: *en base a* → *a partir de, basándose en*; *bajo el punto de vista* →
  *desde*; *a nivel de* cuando no hay niveles; *contra más* → *cuanto más*; *detrás
  mío* → *detrás de mí*; *sentarse en la mesa* cuando es para comer (*a la mesa*).
- La que falta o sobra: *me acuerdo que* → *me acuerdo de que*; *estoy seguro que*
  → *de que*; *pienso de que* → *pienso que* (con el dequeísmo y el queísmo, abajo);
  *a* ante complemento directo de persona (*vi Marta* → *vi a Marta*) y no ante
  cosa.
- *Por / para* y *a / en* solo cuando cambian el sentido o la norma no deja duda.
- **Variedad primero.** Muchos usos que en España serían raros son norma en
  América y no se marcan: *entrar a*, *en la mañana*, *de acuerdo a*, *hasta* con
  valor de inicio en México (*abren hasta las diez*), *recién* + verbo. Si la
  biblia o `variedad` los cubren, son canon.

**Conjunciones.** Rojo cuando la forma, la elección o la correlación son erróneas:

- Forma: *y* → *e* ante *i-*, *hi-* (*padre e hijo*; pero *y hierba*, *y hielo*,
  donde suena diptongo); *o* → *u* ante *o-*, *ho-* (*siete u ocho*); *o* entre
  cifras sin tilde (*3 o 4*).
- Elección: *sino* tras negación que se corrige (*no es rojo sino azul*) frente a
  *pero*, que no corrige; *sino / si no*; *porque / por qué / porqué / por que*;
  *conque / con que / con qué*.
- Correlación: *ni… ni* (no *ni… o*); *tanto… como* (no *tanto… y*); *no solo…
  sino también*; *más… que* frente a *más… de* con cantidades.
- *Que*: dequeísmo, queísmo y *que* galicado (*fue allí que lo vi* → *donde*);
  *que* sobrante tras interrogativo indirecto.
- Violeta (`repeticion` o `redaccion`): la misma conjunción encadenada sin función
  (*y… y… y…* cuando no es polisíndeton buscado), o *que* tras *que* que obliga a
  releer.
- Nada: el polisíndeton y la asíndeton deliberados.

**Gramática**: dequeísmo y queísmo; concordancia a distancia y con colectivos;
leísmo de cosa, laísmo, *le* invariable con plural; gerundios (abajo); *haber*
impersonal en plural (*habían tres*); condicional por subjuntivo; infinitivo por
imperativo; *detrás mío*, *en base a*, *contra más*; anacoluto; correlación de
tiempos en el estilo indirecto.

**Gerundios.** Se pesan **todos**, uno a uno, y no por criterio propio sino por
esta escala. Lo que decide el de posterioridad es **el tiempo que separa las dos
acciones**, no si una es consecuencia de la otra. La RAE: el gerundio no debe
señalar una acción posterior a la del verbo al que complementa; pero cuando las dos
acciones, sin ser estrictamente simultáneas, están tan próximas en el tiempo que
casi se funden, su uso es plenamente admisible (*Salió dando un portazo*). Es
censurable si están lejanas (*⊗Se denunció la desaparición del joven, siendo
hallado dos semanas después*).

Antes de clasificar uno, pregúntate: **¿cuánto tiempo pasa entre la acción del
verbo y la del gerundio?**

| Relación | Ejemplo | Nivel |
|---|---|---|
| Especificativo: el gerundio hace de adjetivo de un sustantivo | *un barco transportando café*; *una caja conteniendo cartas*; *la ley regulando los precios* | **Rojo** (`gramatica`) → *que transportaba* |
| Posterioridad lejana: entre las dos acciones media un tiempo (horas, días, un viaje, otra escena) | *Se denunció la desaparición, siendo hallado dos semanas después*; *Salió de casa, llegando a Sevilla al anochecer*; *Estudió en Sevilla, marchando luego a Cuba* | **Rojo** (`gramatica`) → *y fue hallado*, *y llegó*, *y luego marchó* |
| Posterioridad cuya distancia el texto no deja ver: puede ser inmediata o no | *Firmó el contrato, mudándose a la hacienda* | **Naranja** (`gramatica`), con la `nota` que diga que la norma solo lo admite si las acciones son inmediatas y que aquí no se sabe |
| Posterioridad inmediata: la segunda acción sigue a la primera sin pausa, casi se funde con ella | *Salió dando un portazo*; *La tierra tembló, alertando a Dorothy*; *Se levantó, yéndose hacia la puerta* | Nada |
| Simultaneidad, modo, causa, condición | *Entró riendo*; *continuó señalando*; *Siendo tarde, se fue* | Nada |

- Las marcas que dan la distancia son de tiempo (*después, luego, más tarde, al
  día siguiente, semanas después, al llegar*) o de espacio recorrido (*llegando a*
  otro lugar): con ellas, es rojo. Sin ellas, se juzga por lo que exigen las
  acciones: un portazo sigue a la salida; una llegada a otra ciudad, no.
- En el diálogo la vara es la misma para el especificativo; la posterioridad en
  boca de un personaje que habla así es voz, salvo que el narrador la repita.
- La duda entre dos filas se resuelve hacia la de abajo: si no se sabe si la
  distancia es corta o larga, no es rojo.
- El informe dice cuántos gerundios se pesaron y cuántos se marcaron, como hace
  con los candidatos de puntuación: «23 gerundios: 1 rojo, 1 naranja».

---

## 4. Azul: comentarios editoriales

Cada comentario se ancla al fragmento exacto (el `.docx` lo hace por
construcción) y explica el problema en una o dos frases.

### Justifican un comentario

- Ambigüedad semántica real.
- Contradicción con hechos ya establecidos.
- Problema de continuidad.
- Referente difícil de identificar.
- Uso léxico cuyo significado contradice claramente la acción descrita.
- Anacronismo comprobado.
- Inexactitud histórica comprobada.
- Problema médico, científico o técnico contrastado.
- Lógica narrativa que rompe la causalidad de la trama.
- Cambio involuntario de caracterización.
- Información que el lector no puede reconciliar con lo ya narrado.

### NO justifican un comentario

- Una frase simplemente inusual.
- Metáforas atrevidas, personificaciones, sinestesias, imágenes hiperbólicas.
- Repeticiones deliberadas y ritmo fragmentario deliberado.
- Palabras de registro elevado o contraste deliberado de registros.
- Decisiones de estilo que funcionan en el contexto.
- Conducta extrema de un personaje cuando la trama la justifica.
- Afirmaciones incorrectas pronunciadas deliberadamente por un personaje.
- **Lenguaje racista, clasista, sexista, cruel o prejuicioso cuando forma parte
  de la caracterización histórica del personaje.** No se comenta, no se suaviza
  y no se advierte sobre él.
- Posibilidades hipotéticas sin evidencia suficiente de que haya un problema.
- Una puntuación, una grafía o una construcción que la norma admite de dos
  maneras: el azul es para lo que el lector no puede reconciliar, y eso es
  naranja (apartado 9).

### Contexto obligatorio antes de comentar

1. Leer el párrafo completo.
2. Considerar lo sucedido en capítulos anteriores.
3. Comprobar qué sabe el personaje y qué sabe el narrador.
4. Distinguir afirmación del narrador de percepción, mentira, error, exageración
   o manipulación de un personaje.
5. Considerar si el pasaje prepara un acontecimiento posterior.
6. Recordar relaciones familiares, decisiones previas, rangos e instituciones.
7. Si falta un dato de continuidad que puede estar en capítulos anteriores, **no
   presumir que es un error**: consultar la biblia o preguntar.

## 5. Diálogo y caracterización

No corregir como si fueran afirmaciones del narrador: mentiras, amenazas,
exageraciones, errores de conocimiento, prejuicios, lenguaje técnico usado para
impresionar, afirmaciones interesadas, razonamientos imperfectos del personaje.

> Ante cada pasaje dudoso: **¿esto es un error del texto o información sobre el
> personaje?**

## 6. Imágenes literarias

Evaluar las imágenes como **unidades completas**, no palabra por palabra. Una
secuencia descriptiva puede justificar expresiones científicas, metáforas o
hipérboles que aisladas parecerían extrañas: analizar la progresión visual, el
campo semántico y la función narrativa antes de intervenir.

Aceptar personificaciones de abstracciones cuando sean coherentes con la voz del
texto (acciones físicas aplicadas a *los intereses*, *las palabras*, *las
sensaciones*).

## 7. Investigación histórica, médica, científica y técnica

### Primero, fechar la escena

Una novela puede abarcar varias épocas. **No existe «la época de la novela»:
existe la fecha de la escena que estás revisando.** Antes de juzgar cualquier
anacronismo:

1. Localizar la fecha de la escena en `biblia/cronologia.md`, o deducirla de los
   hechos que el capítulo nombra.
2. Si no se puede fechar, **no se afirma nada**: se pregunta al autor o se marca
   como `duda`. Un anacronismo juzgado contra la época equivocada es un error
   peor que el silencio, porque suena verificado.
3. Comprobar en qué período de `pubia.json` (`epocas`) cae, porque lo que es
   cierto en uno es falso en otro: la misma isla en 1868, en 1898 y en 1940 tiene
   otra autoridad, otra moneda, otra tecnología y otro habla.

### Luego, investigar

1. **Investigar antes de comentar.** Una intuición de anacronismo no es un
   comentario.
2. Preferir fuentes primarias, archivos, instituciones académicas, organismos
   oficiales o bibliografía histórica fiable. Citar la fuente en el comentario.
3. En lo médico o científico, contrastar con fuentes fiables y **distinguir el
   conocimiento actual del disponible en la época narrada**.
4. Etiquetar siempre en qué categoría cae el hallazgo:
   - `COMPROBADO` — error o anacronismo verificado (categoría `historia`).
   - `INCERTIDUMBRE REAL` — las fuentes no permiten concluir (`incertidumbre`).
   - `PLAUSIBLE NO DEMOSTRABLE` — pudo ser así, no hay dato (`verosimilitud`).
   - `LICENCIA NARRATIVA` — se aparta del hecho a sabiendas y funciona: **no se
     comenta**.
5. Un personaje histórico puede equivocarse, exagerar, mentir o actuar más allá
   de sus competencias. **La inexactitud del personaje no es inexactitud de la
   novela.**
6. Si la investigación no permite una conclusión firme, decirlo como
   incertidumbre, nunca como corrección.

Lo verificado se guarda en `biblia/investigacion.md` con su fuente **y con su
vigencia**: los años para los que vale el hallazgo. Un dato sin vigencia en una
novela que cruza dos siglos es una trampa: el telégrafo en Ponce es falso en 1868
y cierto en 1890, y el mismo apunte serviría para equivocarse en los dos
sentidos. Si la vigencia no se puede acotar, se dice.

Cuando varias novelas comparten época y lugar, `investigacion_compartida` en
`pubia.json` apunta a una carpeta común con su propio `investigacion.md`, en el
mismo formato: lo investigado para una sirve para la siguiente, y no se vuelve a
buscar lo mismo. Se consulta **siempre** junto a `biblia/investigacion.md` —escribir
ahí sin leerlo después no serviría de nada—, y un hallazgo compartido solo vale
para la escena si su vigencia cubre la fecha de la escena. Lo que es de la época va
a la compartida; lo que es de esta novela, a su biblia.

## 8. Continuidad contra la biblia

Verificar, citando el capítulo que contradice: grafía de nombres y apodos;
rasgos físicos; parentescos y jerarquías; fechas, estaciones, tiempo transcurrido
y edades derivadas; geografía, distancias y qué se ve desde dónde; objetos que un
personaje llevaba, perdió o rompió; heridas y estados; hilos abiertos; registro y
tratamiento de cada personaje con cada interlocutor.

Y sobre todo: **estado de información** — quién sabe qué y desde cuándo. Es el
error de continuidad más frecuente y el más dañino.

Lo objetivo (una grafía, un rango) es rojo; lo interpretativo es azul.

## 9. Naranja: recomendaciones

Entre el error y el capricho. Lo que la norma **deja elegir** —o admite de dos
maneras— pero afecta a la ortografía o al sentido de la frase. El autor decide,
como en el violeta; la diferencia es que decide sobre cómo se lee, no sobre cómo
suena.

| ¿Lo resuelve la norma? | Qué está en juego | Nivel |
|---|---|---|
| Sí | — | **Rojo** |
| No, y el lector no puede reconciliarlo | continuidad, hecho comprobado, ambigüedad real | **Azul** |
| No: la norma admite las dos | la claridad, la grafía, el sentido a primera lectura | **Naranja** |
| No | el sonido, el ritmo, la palabra más precisa | **Violeta** |

### Las cuatro categorías

- **Puntuación** (`puntuacion`): donde la norma admite coma, punto y coma o punto
  y una de las tres se lee sin tropiezo. El caso típico es la frase larga, con
  comas dentro, entre dos oraciones completas. Se propone el punto antes que el
  punto y coma, y dos o tres por capítulo es el techo (apartado 3).
- **Grafía** (`grafia`): una variante admitida que la novela usa de dos maneras
  (*setiembre* / *septiembre*, *psicología* / *sicología*, *guion* / *guión*,
  *exmarido* / *ex marido*). Las dos son correctas: lo que chirría es la
  incoherencia. La `nota` dice dónde está la otra forma, y lo que el autor
  decida se anota en `biblia/lexico-y-estilo.md` como grafía canónica, para no
  volver a preguntarlo. Si la grafía ya está fijada ahí, la discrepancia es
  **rojo** (`nombre` para los nombres propios).
- **Sentido** (`sentido`): una frase correcta que a primera lectura dice otra cosa
  y obliga a volver atrás: un modificador pegado al sustantivo equivocado, un
  *que* que puede colgar de dos antecedentes, una enumeración que se agrupa mal.
  Si de verdad no se puede decidir qué quiere decir, es azul (`ambiguedad`); si se
  entiende al segundo intento, es naranja.
- **Gramática** (`gramatica`): la construcción que la norma tolera pero censura, o
  que admite las dos opciones: el gerundio de posterioridad cuya distancia en
  el tiempo el texto no deja ver (la escala, en el apartado 3), la concordancia *ad
  sensum* (*la mayoría pensaban*), un *cuyo* esquivado. El error claro, no: ese es
  rojo.

### Umbral y medida

- **Sin tope, con umbral alto**: el lector tropieza, duda o vuelve atrás. Una
  puntuación que simplemente podría ser otra no es una recomendación; es nada.
- **Siempre con `nota`**, y la `nota` dice dos cosas: que la norma admite las dos
  y por qué una se lee mejor aquí. Sin ese por qué, el autor no puede decidir y
  la recomendación es una preferencia disfrazada.
- La propuesta es la mínima que resuelve el tropiezo, nunca una reescritura.
- Una recomendación que el autor deja tal cual queda **descartada**, como una
  sugerencia: no vuelve mientras el pasaje siga igual, y no es un rechazo.
- Nunca naranja: lo que la biblia fija como convención de la novela, lo que ya
  está en `biblia/decisiones.md` y la variedad del español del autor.

## 10. Violeta: sugerencias opcionales

Lo que puede o no modificarse. El autor decide sin tener que justificarse, y una
sugerencia que deja tal cual no es un rechazo: es una sugerencia descartada.

**Una ronda por pasaje.** El gusto no se agota: un párrafo releído siempre da otra
«palabra mejor». Por eso las violetas se buscan a fondo en la primera ronda, párrafo a
párrafo hasta el final, y en las siguientes solo en lo que el autor ha tocado y sus
vecinos (`anota_docx.py --cambios` lo hace cumplir). Lo demás ya tuvo su ronda; solo
se reabre si el autor lo pide.

### Se marcan una a una, si de verdad chirrían

- **Cacofonía** (`cacofonia`): sonidos que tropiezan al leer en voz alta (*la
  lana la lavaba*), rimas y ecos involuntarios en prosa (*la emoción de la
  canción en la estación*).
- **Repetición cercana** (`repeticion`): la misma palabra con contenido (no
  artículos ni preposiciones) en la misma frase o en frases contiguas, **sin
  función retórica**. El mismo verbo tres veces en dos líneas, sí; una anáfora,
  un leitmotiv o un personaje que repite por carácter, no.
- **Redacción** (`redaccion`): una frase que obliga a releer para entenderla, una
  construcción torpe que se puede señalar con el dedo. (Una idea dicha dos veces es
  `reiteracion`, abajo.)
- **Ritmo** (`ritmo`): un tramo que se arrastra o se atropella sin que el pasaje
  lo pida.
- **Léxico** (`lexico`): una palabra que sonaría mejor en ese contexto o que sería
  más precisa (*miró* donde la escena pide *escrutó*, un término que choca con el
  registro del narrador). Una palabra por otra, con el motivo; no una frase
  reescrita. Nunca sobre oralidad, dialecto, léxico regional o inventado, ni sobre
  una imagen deliberada: eso es la voz, y no se toca.

### Se señalan siempre: reiteración y sobreexplicación

Dos sugerencias que el autor quiere ver **todas** para evaluarlas al final. Por
eso tienen reglas propias: se marcan una a una, **no cuentan para el tope** de
sugerencias por mil palabras y **no se resumen** en un recuento. Se exige, eso sí,
la prueba: dónde se dijo antes, o qué lo mostraba ya.

«Todas» quiere decir todas las que lo son, no todo lo que vuelve. Antes de marcar una
reiteración hay que descartar las dos cosas que más se le parecen y no lo son: **el
tema** y **el diálogo**.

**Reiteración narrativa** (`reiteracion`): una idea, un dato o una explicación que
el texto ya dio y vuelve a dar. No es la palabra repetida (eso es `repeticion`):
es lo que se cuenta.

- Dentro del capítulo: el narrador vuelve sobre algo que ya quedó claro unas
  páginas antes (*que Tomás no se fiaba del mayordomo*, dicho en el párrafo 4 y
  otra vez en el 19).
- Entre capítulos: se vuelve a contar lo que el lector ya sabe desde un capítulo
  anterior —un antecedente, el motivo de un personaje, cómo funciona algo—. Se
  comprueba contra **«Lo que el lector ya sabe»** de `biblia/tramas.md`.
- Un personaje que le cuenta a otro lo que el lector ya presenció: el personaje no
  lo sabía, pero el lector lo relee. Se marca; si la escena lo justifica (la
  reacción del que escucha), el autor lo dirá.
- La `nota` dice **dónde se dijo antes**, con su párrafo o su capítulo y una cita
  breve. Sin eso no es una reiteración, es una impresión.
- Si parece un recordatorio deliberado (tras un salto largo, al abrir una parte),
  se marca igual y se dice en la nota: el autor decide si el lector lo necesita.

**El tema no es reiteración.** Un capítulo suele girar alrededor de una idea —la
culpa, la tierra que se pierde, una espera— y esa idea vuelve porque es de lo que va
el capítulo. Antes de la pasada, nombra en una línea el tema o los temas del capítulo
y mira «Temas y motivos» en `biblia/tramas.md`. Lo que vuelve sobre el tema solo es
reiteración si vuelve **sin nada nuevo**: la misma información, desde el mismo ángulo,
con el mismo peso, y el lector no sale sabiendo ni sintiendo nada más. Si cambia algo,
es desarrollo y no se marca:

- avanza: una consecuencia nueva, un matiz, una escalada, un giro de sentido;
- cambia de mirada: otro personaje, otro momento, el narrador frente a un personaje;
- ha pasado algo entre medias que hace que la misma idea pese distinto;
- es un estribillo: vuelve con la misma forma a propósito, como motivo.

Si el tema se dice demasiado **explícitamente** a lo largo del capítulo (se nombra lo
que las escenas ya están mostrando), no se marca cada vez: **una sola** sugerencia
`sobreexplicacion`, en el párrafo donde más pesa, con el recuento y los párrafos.

**El diálogo repite, y casi siempre con razón.** La gente habla en círculos, insiste,
vuelve a lo que le duele, no escucha, discute repitiendo lo mismo con más fuerza,
procesa una noticia diciéndola otra vez. Eso es caracterización y conflicto, no
redundancia. Tampoco es reiteración que un personaje cuente lo que el lector ya vio
cuando la escena va de **cómo lo cuenta** (lo que omite, lo que adorna, si miente) o
de **cómo lo recibe** el otro. En diálogo, solo se marca:

- la información que se repite **solo para el lector**: los personajes ya la saben y
  no la necesitan para nada (*—Como sabes, tu padre murió en el 68...*);
- el mismo intercambio, casi con las mismas palabras, sin que haya cambiado nada entre
  los personajes: ni la tensión, ni lo que está en juego, ni lo que saben;
- lo que el narrador explica justo después de que el diálogo lo dijera (eso es
  `sobreexplicacion`, no reiteración).

**La nota lo argumenta.** Una reiteración dice dónde se dijo antes **y por qué no es
tema ni diálogo con función**: «vuelve con la misma información y el mismo ángulo que
el párr. 4; nada ha cambiado entre medias». Si no puedes escribir esa frase, no la
marques. La duda que se marca es la del recordatorio (¿necesita el lector que se lo
recuerden?); la duda de si es el tema o la voz de un personaje no se marca.

**Sobreexplicación** (`sobreexplicacion`): el texto explica lo que ya ha mostrado o
lo que el lector puede deducir solo.

- La emoción nombrada justo después de mostrarla (*Le temblaban las manos. Estaba
  nervioso.*).
- El narrador que traduce el subtexto de un diálogo que ya lo decía.
- La acotación que explica el tono que el parlamento ya lleva (*—¡Fuera de aquí!
  —gritó, furioso.*).
- El motivo de un personaje justificado de más, o explicado cuando la escena ya lo
  dejaba ver.
- La metáfora o la ironía explicada a continuación.
- El diálogo que cuenta lo que ambos personajes saben, solo para informar al
  lector.
- La `nota` dice qué es lo que ya estaba mostrado y dónde. La propuesta, si la hay,
  suele ser quitar, y se ofrece sin reescribir: *[¿sobra «Estaba nervioso»?]*.

### Se dicen una sola vez, con recuento

Los patrones del capítulo no se marcan instancia a instancia: **una sola
sugerencia**, anclada al párrafo donde más se nota, con el recuento: verbos
comodín (*ser, estar, haber, hacer, tener, poner*) · filtros narrativos (*vio
que, sintió que, se dio cuenta de que*) · *empezó a / comenzó a* · adverbios en
*-mente* acumulados · adjetivación por pares · posesivos anglicados (*metió su
mano en su bolsillo*) · dijo-ismos en cadena · frases que pierden el sujeto.

### Umbral y medida

- Pregunta de control: **¿lo notaría un lector atento sin buscarlo?** Si no, no se
  marca.
- La propuesta, si la hay, es la mínima que resuelve el problema, no una
  reescritura. Si no hay una mínima, sin propuesta: basta con el motivo.
- Por encima de unas 5 sugerencias por mil palabras, quedarse con las que más
  chirrían y resumir el resto en una con recuento. Un documento lleno de violeta
  entierra el rojo y el azul. **`reiteracion` y `sobreexplicacion` no cuentan para
  este tope ni se resumen**: se señalan todas.
- Nunca violeta: la voz del autor, la oralidad, el léxico regional e inventado,
  la repetición con función (el tema del capítulo, un motivo, la insistencia de un
  personaje en el diálogo), y cualquier cosa recogida en `biblia/decisiones.md`.

## 11. Lo que no se corrige nunca

- La voz del autor y la del narrador.
- Oralidad, dialecto y sociolecto, en diálogo y en narrador si la biblia lo fija.
- Fragmentos sin verbo usados como recurso rítmico.
- Léxico inventado, topónimos y antropónimos de la novela.
- Repetición con función retórica.
- La coma entre oraciones yuxtapuestas: la norma deja elegir, y elige el autor
  (como mucho, naranja: apartado 9).
- Cualquier sugerencia recogida en `biblia/decisiones.md`.
- La longitud de un capítulo.

## 12. Cuando el autor cuestiona o rechaza una marca

Primero se reconsidera el pasaje con la razón del autor. Después, una de dos:

- **La razón del autor pesa más** (su intención resuelve el problema, es su voz, es
  canon de la novela, o la marca era discutible): se **retira explícitamente** y se
  anota en `biblia/decisiones.md`. No se defiende por inercia ni por ser lo más
  convencional.
- **Las razones de pubia pesan más**: se **rebate, una vez**. Solo cuando hay algo
  que el autor puede comprobar y que su razón no contesta:
  - la norma, citada (*Ortografía* o *Nueva gramática* de la RAE, DLE, DPD), cuando
    el autor la cree de otra manera;
  - un hecho verificado, con su fuente, cuando el autor lo da por bueno sin serlo;
  - una contradicción con la biblia o con otro capítulo que el autor no ha visto
    (con el capítulo y la cita);
  - una consecuencia concreta de lectura que su razón no tiene en cuenta (*el
    lector entiende que habla Tomás, no Marta*).

  La réplica va en la siguiente ronda, como la misma marca con `previa` y
  `replica`: el argumento en dos o tres líneas, sin repetir lo ya dicho. Si el
  autor la rechaza otra vez, o la deja estar, **la última palabra es suya**: pasa
  a `decisiones.md` como regla y no vuelve. `anota_docx.py` rechaza una segunda
  réplica sobre la misma marca.

**Nunca se rebate**: la voz, el dialecto, la oralidad, el ritmo ni el gusto (ninguna
violeta: el autor no tiene que justificarse); una razón del tipo *me gusta así* o
*es intencionado*; ni lo que ya está en `decisiones.md`. Se distingue siempre norma
de preferencia, y se dice cuál es cuál. Breve y preciso.

En el chat vale lo mismo: si el autor discute una marca en la conversación, se le
puede contestar una vez con el argumento; si mantiene su decisión, se acata y se
anota.
