#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Comprobador mecanico de puntuacion y rayas de dialogo.

La puntuacion y las rayas son rojo por norma, y son justo lo que se escapa
cuando se lee por el sentido. Este script recorre la fuente de un capitulo y
lista los CANDIDATOS que una regla mecanica puede ver: raya de dialogo mal
escrita o mal espaciada, raya de cierre que sobra o puntuacion antes de ella,
inciso que no es de habla sin puntuar el parlamento, signos de apertura que
faltan, espacios antes de un signo o que faltan despues, puntos suspensivos mal
contados, punto antes de comillas de cierre, mayuscula tras coma o punto y coma,
minuscula tras punto, conectores sin coma, vocativos sin coma, comillas,
parentesis o rayas de inciso desparejados, y comillas del idioma: latinas «»
si el texto es en espanol, inglesas “” si es en ingles.

Es un suelo, no un techo: lo que necesita entender la frase (coma entre sujeto y
verbo, relativo explicativo) lo sigue buscando la pasada de puntuacion. Y es una
lista de candidatos, no de errores: cada uno se resuelve, marcandolo en rojo o
descartandolo con su motivo. Solo busca lo normativo, asi que ningun candidato es
naranja: la coma entre dos oraciones yuxtapuestas no se busca aqui ni se corrige,
porque la norma admite coma, punto y coma o punto y ahi elige el autor.

Uso, desde la carpeta de la novela:
  uv run revisar_puntuacion.py --fuente revisiones/cap-12/cap-12-v2.fuente.json \
    --config pubia.json --salida revisiones/cap-12/cap-12-v2.puntuacion.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

MAY = "A-ZÁÉÍÓÚÜÑ"
MIN = "a-záéíóúüñ"
LETRA = MAY + MIN
ABREVIATURAS = {"etc", "sr", "sra", "srta", "dr", "dra", "d", "dña", "pág", "págs", "cap", "caps",
                "núm", "aprox", "art", "vol", "ej", "p", "pp", "ud", "uds", "vd", "vds", "lic",
                "ing", "gral", "cía", "av", "sto", "sta", "fr", "mons", "excmo", "ilmo"}
CONECTORES = ["sin embargo", "no obstante", "es decir", "por tanto", "por lo tanto",
              "por consiguiente", "por último", "en cambio", "por ejemplo", "o sea",
              "por otra parte", "por otro lado", "en primer lugar", "en fin"]
VOCATIVOS = ["hola", "adiós", "gracias", "oye", "oiga", "mira", "mire", "ven", "venga", "vamos",
             "escucha", "escuche", "perdón", "perdone", "buenos días", "buenas tardes",
             "buenas noches", "calla", "cállate", "espera", "espere", "anda", "toma", "tome",
             "sí", "no", "claro", "bueno"]


class Hallazgos:
    def __init__(self) -> None:
        self.lista: list[dict] = []
        self._vistos: set[tuple] = set()

    def add(self, p: dict, regla: str, inicio: int, fin: int, explicacion: str,
            propuesta: str | None = None, categoria: str = "puntuacion") -> None:
        texto = p["texto"]
        inicio, fin = max(0, inicio), min(len(texto), fin)
        if fin <= inicio:
            return
        clave = (p["id"], regla, inicio)
        if clave in self._vistos:
            return
        self._vistos.add(clave)
        buscar = texto[inicio:fin]
        ocurrencia = texto.count(buscar, 0, inicio) + 1
        h = {"parrafo": p["id"], "regla": regla, "categoria": categoria, "buscar": buscar,
             "ocurrencia": ocurrencia, "explicacion": explicacion}
        if propuesta is not None:
            h["propuesta"] = propuesta
        self.lista.append(h)


def contexto(texto: str, i: int, j: int, antes: int = 12, despues: int = 12) -> tuple[int, int]:
    """Amplia un tramo a palabras completas a cada lado, para que el anclaje sea legible."""
    a = max(0, i - antes)
    while a > 0 and texto[a - 1] not in "  ":
        a -= 1
    b = min(len(texto), j + despues)
    while b < len(texto) and texto[b] not in "  ":
        b += 1
    return a, b


def palabras_minuscula(parrafos: list[dict]) -> set[str]:
    """Palabras que el capitulo escribe alguna vez en minuscula: no son nombres propios."""
    vistas: set[str] = set()
    for p in parrafos:
        for w in re.findall(rf"(?<![{LETRA}])[{MIN}][{LETRA}]*", p["texto"]):
            vistas.add(w)
    return vistas


def es_nombre(palabra: str, minusculas: set[str]) -> bool:
    return palabra[:1].isupper() and palabra.lower() not in minusculas


def revisar_dialogo(p: dict, h: Hallazgos, raya: str) -> None:
    t = p["texto"]
    m = re.match(r"^\s*([-–])\s*(?=[¿¡«\"" + LETRA + "])", t)
    if m and raya == "—":
        a, b = contexto(t, m.start(1), m.end(1), 0, 8)
        h.add(p, "raya-dialogo", a, b, "El dialogo se abre con raya (—), no con guion ni semirraya.",
              "—" + t[m.end(1):b].lstrip(), "dialogo")
    if re.match(r"^—\s+\S", t):
        a, b = contexto(t, 0, 2, 0, 8)
        h.add(p, "espacio-tras-raya", a, b, "Sin espacio tras la raya de apertura: «—No vendrá».",
              "—" + t[1:b].lstrip(), "dialogo")
    # Raya de inciso pegada al parlamento: «voy—dijo» -> «voy —dijo».
    for m in re.finditer(rf"([^\s—(\[«])—(?=[{MIN}])", t):
        if m.start() == 0:
            continue
        a, b = contexto(t, m.start(), m.end(), 10, 8)
        h.add(p, "espacio-antes-inciso", a, b,
              "La raya que abre el inciso va separada del parlamento por un espacio y pegada al "
              "inciso: «—Ya voy —dijo».", t[a:m.start() + 1] + " —" + t[m.end():b], "dialogo")
    # Raya de inciso con espacio a los dos lados: «voy — dijo».
    for m in re.finditer(r"\S\s—\s+(?=\S)", t):
        if m.start() == 0:
            continue
        a, b = contexto(t, m.start(), m.end(), 8, 8)
        h.add(p, "espacio-tras-raya-inciso", a, b,
              "La raya del inciso va pegada al texto que abre: «—Ya voy —dijo».", None, "dialogo")
    # Signo antes de la raya de cierre: «dijo.—» / «dijo,—» -> «dijo—.» / «dijo—,».
    for m in re.finditer(r"[.,;:](?=—)", t):
        if m.start() < 2:
            continue
        a, b = contexto(t, m.start(), m.end() + 1, 10, 8)
        h.add(p, "signo-antes-de-raya", a, b,
              "Con verbo de habla, el signo va después de la raya de cierre: «—No vendrá —dijo—. "
              "Nunca lo hace».", None, "dialogo")
    # Coma antes de abrir el inciso: «voy, —dijo» -> «voy —dijo—,».
    for m in re.finditer(rf",\s—(?=[{MIN}])", t):
        a, b = contexto(t, m.start(), m.end(), 10, 8)
        h.add(p, "coma-antes-de-inciso", a, b,
              "La coma del parlamento no va antes del inciso sino tras su raya de cierre: "
              "«—Pues —dijo—, no sé».", None, "dialogo")
    # Raya de cierre al final del parrafo: «—Ya voy —dijo—.» -> «—Ya voy —dijo.».
    if t.count("—") >= 3 and re.search(r"—\s*[.]?\s*$", t):
        m = re.search(r"\S+\s*—\s*[.]?\s*$", t)
        a, b = contexto(t, m.start(), len(t), 10, 0)
        h.add(p, "raya-de-cierre-final", a, b,
              "La raya de cierre solo se escribe si el personaje sigue hablando; al final del "
              "párrafo, no: «—Ya voy —dijo.».", None, "dialogo")
    # Inciso que no es de habla sin puntuar antes el parlamento: «Febriles —Stuart salió».
    for m in re.finditer(rf"([^\s.!?…»”\"—])\s—(?=[{MAY}])", t):
        a, b = contexto(t, m.start(), m.end() + 1, 12, 10)
        h.add(p, "inciso-no-de-habla", a, b,
              "Tras la raya, mayúscula: el inciso no es de habla, así que el parlamento se cierra "
              "antes con su punto: «—No vendrá. —Cerró la puerta.». Si es de habla, va en "
              "minúscula. Comprueba cuál de las dos es.", None, "dialogo")


# Comillas segun el idioma del texto. Espanol: latinas «» en primer nivel,
# inglesas “” dentro de ellas y simples ‘’ en el tercero. Ingles: “” y, dentro,
# ‘’; las latinas no se usan. Las rectas (") no son tipograficas en ninguno.
COMILLAS = {"es": ("«", "»"), "en": ("“", "”")}


def idioma_de(valor: str) -> str:
    """'es-PR' -> 'es'; 'en-US' -> 'en'. Lo que no sea ingles se trata como espanol."""
    return "en" if (valor or "").strip().lower().startswith("en") else "es"


def pares_comillas(t: str, abre: str, cierra: str) -> list[tuple[int, int]]:
    """Posiciones (inicio, fin) de cada par abre…cierra; las rectas se emparejan de dos en dos."""
    pares, pila = [], []
    for i, c in enumerate(t):
        if abre == cierra == '"':
            if c == '"':
                if pila:
                    pares.append((pila.pop(), i))
                else:
                    pila.append(i)
        elif c == abre:
            pila.append(i)
        elif c == cierra and pila:
            pares.append((pila.pop(), i))
    return pares


def dentro_de(pares: list[tuple[int, int]], i: int) -> bool:
    return any(a < i < b for a, b in pares)


def revisar_comillas(p: dict, h: Hallazgos, idioma: str) -> None:
    t = p["texto"]
    if idioma == "es":
        latinas = pares_comillas(t, "«", "»")
        # “” dentro de «» es el segundo nivel: correcto. Fuera, van latinas.
        malas = [(a, b, "«", "»") for a, b in pares_comillas(t, "“", "”") if not dentro_de(latinas, a)]
        malas += [(a, b, "“", "”") if dentro_de(latinas, a) else (a, b, "«", "»")
                  for a, b in pares_comillas(t, '"', '"')]
        motivo = ("El texto está en español: comillas latinas «», no inglesas ni rectas "
                  "(las inglesas “” solo dentro de unas latinas).")
    else:
        inglesas = pares_comillas(t, "“", "”")
        malas = [(a, b, "‘", "’") if dentro_de(inglesas, a) else (a, b, "“", "”")
                 for a, b in pares_comillas(t, "«", "»") + pares_comillas(t, '"', '"')]
        motivo = ("The text is in English: curly double quotes “”, not guillemets «» nor "
                  "straight quotes (single ‘’ inside double).")
    for a, b, abre, cierra in sorted(malas):
        if b - a <= 80:
            h.add(p, "comillas-idioma", a, b + 1, motivo, abre + t[a + 1:b] + cierra, "tipografia")
        else:
            x, y = contexto(t, a, a + 1, 0, 12)
            h.add(p, "comillas-idioma", x, y, motivo + f" Ábrelas con {abre} y ciérralas con {cierra}.",
                  None, "tipografia")
    # Una comilla del tipo equivocado sin pareja tambien se ve (la falta de
    # pareja en si la avisa "desparejado").
    ajenas = "“”\"" if idioma == "es" else "«»\""
    vistas = {i for x, y, _, _ in malas for i in (x, y)}
    if idioma == "es":
        vistas |= {i for x, y in pares_comillas(t, "“", "”") for i in (x, y)}
    for i, c in enumerate(t):
        if c in ajenas and i not in vistas:
            x, y = contexto(t, i, i + 1, 0, 12)
            h.add(p, "comillas-idioma", x, y, motivo, None, "tipografia")


def revisar_general(p: dict, h: Hallazgos, minusculas: set[str], idioma: str) -> None:
    t = p["texto"]
    # Signos de apertura que faltan, y aperturas sin cierre (solo en espanol).
    abiertos: list[int] = []
    inicio_frase = 0
    for i, c in enumerate(t if idioma == "es" else ""):
        if c in "¿¡":
            abiertos.append(i)
        elif c in "?!":
            if abiertos:
                abiertos.pop()
            elif i == 0 or t[i - 1] not in "?!":
                a = inicio_frase
                while a < i and t[a] in " —«\"“(":
                    a += 1
                apertura = "¿" if c == "?" else "¡"
                h.add(p, "falta-apertura", a, i + 1, f"Falta el signo de apertura {apertura}.",
                      apertura + t[a:i + 1])
            inicio_frase = i + 1
        elif c in ".…—\n":
            if c == "—" and abiertos:
                continue
            inicio_frase = i + 1
    for i in abiertos:
        a, b = contexto(t, i, i + 1, 0, 20)
        h.add(p, "apertura-sin-cierre", a, b, "Signo de apertura sin su cierre (¿…? / ¡…!).")

    for m in re.finditer(r"(?<=\S) +([,.;:?!)»”])", t):
        if t[m.start(1):m.start(1) + 3] == "...":
            continue
        a, b = contexto(t, m.start(), m.end(), 10, 0)
        h.add(p, "espacio-antes-de-signo", a, b, "Sobra el espacio antes del signo.",
              t[a:m.start()] + t[m.start(1):b])
    for m in re.finditer(rf"([,;:])(?=[{LETRA}¿¡«—])", t):
        a, b = contexto(t, m.start(), m.end(), 10, 10)
        h.add(p, "falta-espacio-despues", a, b, "Falta el espacio después del signo.",
              t[a:m.end()] + " " + t[m.end():b])
    for m in re.finditer(rf"([?!])(?=[{LETRA}])", t):
        a, b = contexto(t, m.start(), m.end(), 10, 10)
        h.add(p, "falta-espacio-despues", a, b, "Falta el espacio después del signo.",
              t[a:m.end()] + " " + t[m.end():b])
    for m in re.finditer(rf"(?<![.{MAY}])([{LETRA}]{{2,}})\.(?=[{MAY}¿¡«])", t):
        a, b = contexto(t, m.start(1), m.end() + 1, 0, 10)
        h.add(p, "falta-espacio-despues", a, b, "Falta el espacio después del punto.",
              t[a:m.end()] + " " + t[m.end():b])

    for m in re.finditer(rf"(?<![.{LETRA}])([{LETRA}]{{2,}})\.(?=[{MIN}])", t):
        if m.group(1).lower() in ABREVIATURAS:
            continue
        a, b = contexto(t, m.start(1), m.end() + 1, 0, 10)
        h.add(p, "falta-espacio-despues", a, b,
              "Falta el espacio después del punto (y tras punto, mayúscula).")
    m = re.match(rf"^[—\s«\"“(¿¡]*([{MIN}][{LETRA}]*)", t)
    if m:
        a, b = contexto(t, 0, m.end(1), 0, 0)
        h.add(p, "minuscula-inicio", a, b, "El párrafo (o el parlamento) empieza en minúscula.")

    for m in re.finditer(r"(?<!\.)\.\.(?!\.)|\.{4,}|…\.|\.\.\.\.", t):
        a, b = contexto(t, m.start(), m.end(), 10, 0)
        h.add(p, "puntos-suspensivos", a, b,
              "Puntos suspensivos: tres, ni dos ni cuatro, y sin punto añadido detrás.")
    for m in re.finditer(r"[?!]\.(?!\.)", t):
        a, b = contexto(t, m.start(), m.end(), 10, 0)
        h.add(p, "punto-tras-interrogacion", a, b,
              "Tras el signo de cierre de interrogación o exclamación no se pone punto.",
              t[a:m.start() + 1] + t[m.end():b])
    for m in re.finditer(r",,|;;|::|,\.|\.,|,;|;,", t):
        a, b = contexto(t, m.start(), m.end(), 10, 0)
        h.add(p, "signo-doble", a, b, "Dos signos de puntuación seguidos donde va uno.")
    for m in re.finditer(r"(?<![?!.])\.([»”\"])", t) if idioma == "es" else ():
        a, b = contexto(t, m.start(), m.end(), 12, 0)
        h.add(p, "punto-antes-de-comillas", a, b,
              "El punto va después de las comillas de cierre, no antes: «no».",
              t[a:m.start()] + m.group(1) + ".")

    for m in re.finditer(rf"(?<![.])\.\s+([{MIN}][{LETRA}]*)", t):
        previa = re.search(rf"([{LETRA}]+)\.\s+\S*$", t[:m.end(1)])
        if previa and previa.group(1).lower() in ABREVIATURAS:
            continue
        a, b = contexto(t, m.start(), m.end(), 10, 0)
        h.add(p, "minuscula-tras-punto", a, b, "Tras punto, mayúscula.")
    for m in re.finditer(rf"([,;])\s+([{MAY}][{MIN}]+)", t):
        if es_nombre(m.group(2), minusculas):
            continue
        a, b = contexto(t, m.start(), m.end(), 10, 0)
        h.add(p, "mayuscula-tras-coma", a, b,
              f"Mayúscula tras «{m.group(1)}» en una palabra que el capítulo escribe en minúscula: "
              "no es nombre propio.")

    for conector in CONECTORES if idioma == "es" else []:
        for m in re.finditer(rf"(?i)(?<![{LETRA}])({conector})(?![{LETRA}])(?!\s*[,.;:?!)»—])"
                             rf"(?!\s+(?:que|de|el|la|lo|los|las|su|sus|eso|esto|ello)\b)", t):
            a, b = contexto(t, m.start(1), m.end(1), 0, 10)
            h.add(p, "coma-tras-conector", a, b, f"«{m.group(1)}» como conector lleva coma detrás.",
                  t[a:m.end(1)] + "," + t[m.end(1):b])

    for voc in VOCATIVOS if idioma == "es" else []:
        for m in re.finditer(rf"(?i)(?<![{LETRA}])({voc})\s+([{MAY}][{MIN}]+)(?![{LETRA}])", t):
            if not es_nombre(m.group(2), minusculas):
                continue
            a, b = m.start(1), m.end(2)
            h.add(p, "vocativo-sin-coma", a, b,
                  f"«{m.group(2)}» parece un vocativo: va entre comas.",
                  f"{m.group(1)}, {m.group(2)}")

    for abre, cierra, nombre in (("«", "»", "comillas latinas"), ("“", "”", "comillas inglesas"),
                                 ("(", ")", "paréntesis")):
        if t.count(abre) != t.count(cierra):
            i = t.find(abre) if t.count(abre) > t.count(cierra) else t.find(cierra)
            a, b = contexto(t, i, i + 1, 0, 20)
            h.add(p, "desparejado", a, b,
                  f"{nombre.capitalize()} sin pareja en el párrafo (salvo cita que sigue en el "
                  f"párrafo siguiente).")
    revisar_comillas(p, h, idioma)

    if p["tipo"] == "narracion" and t.count("—") % 2 == 1:
        i = t.rfind("—")
        a, b = contexto(t, i, i + 1, 10, 10)
        h.add(p, "inciso-sin-cerrar", a, b,
              "Inciso con raya que se abre y no se cierra: en la narración, la raya de cierre va "
              "siempre (también antes del punto final: «llegó tarde —como siempre—.»).", None,
              "puntuacion")


def main() -> int:
    ap = argparse.ArgumentParser(description="Candidatos mecanicos de puntuacion y rayas de dialogo.")
    ap.add_argument("--fuente", required=True, help="JSON de leer_manuscrito.py del capitulo")
    ap.add_argument("--config", help="pubia.json: convenciones de raya y comillas")
    ap.add_argument("--idioma", help="es / en (por defecto, el 'idioma' de pubia.json; si no, es)")
    ap.add_argument("--salida", help="JSON con los candidatos")
    args = ap.parse_args()

    fuente = json.loads(Path(args.fuente).expanduser().read_text(encoding="utf-8"))
    config = {}
    if args.config and Path(args.config).expanduser().exists():
        config = json.loads(Path(args.config).expanduser().read_text(encoding="utf-8"))
    conv = config.get("convenciones", {})
    raya = conv.get("raya_dialogo", "—")
    idioma = idioma_de(args.idioma or config.get("idioma", "es"))
    if conv.get("comillas") and conv["comillas"] != "".join(COMILLAS[idioma]):
        print(f"AVISO: convenciones.comillas dice {conv['comillas']!r}, pero el texto es "
              f"{'inglés' if idioma == 'en' else 'español'}: mando las {''.join(COMILLAS[idioma])}.",
              file=sys.stderr)

    parrafos = [p for p in fuente["parrafos"] if p["tipo"] not in ("titulo", "separador")]
    minusculas = palabras_minuscula(parrafos)
    h = Hallazgos()
    for p in parrafos:
        if p["tipo"] == "dialogo":
            revisar_dialogo(p, h, raya)
        revisar_general(p, h, minusculas, idioma)

    h.lista.sort(key=lambda x: (x["parrafo"], p_index(fuente, x)))
    for n, c in enumerate(h.lista, start=1):
        c["n"] = n
        print(f"  {n:>3}  p{c['parrafo']:<5} {c['regla']:<26} «{c['buscar']}»")

    if args.salida:
        ruta = Path(args.salida).expanduser()
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps({"meta": {"fuente": args.fuente,
                                             "sha256_fuente": fuente["meta"].get("sha256", "")},
                                    "candidatos": h.lista}, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        print(f"JSON: {ruta}")
    por_regla = Counter(c["regla"] for c in h.lista)
    resumen = ", ".join(f"{r} {k}" for r, k in sorted(por_regla.items()))
    print(f"CANDIDATOS: {len(h.lista)} en {len({c['parrafo'] for c in h.lista})} párrafo(s)"
          + (f"  ·  {resumen}" if resumen else ""))
    return 0


def p_index(fuente: dict, c: dict) -> int:
    texto = next(p["texto"] for p in fuente["parrafos"] if p["id"] == c["parrafo"])
    i, desde = -1, 0
    for _ in range(c["ocurrencia"]):
        i = texto.find(c["buscar"], desde)
        desde = i + 1
    return i


if __name__ == "__main__":
    sys.exit(main())
