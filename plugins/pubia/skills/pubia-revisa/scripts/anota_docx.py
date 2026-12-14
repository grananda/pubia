#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["python-docx>=1.2.0"]
# ///
"""Genera el .docx de revision de un capitulo a partir de la fuente y las marcas.

Entradas:
  --fuente  JSON producido por leer_manuscrito.py (texto canonico del manuscrito)
  --marcas  JSON con las marcas de revision (ver references/formato-marcas.md)

Salida: un .docx con cuatro niveles, de mas a menos imperativo:
  - ROJO, en linea: el error objetivo y crucial (ortografia, gramatica,
    concordancia, raya de dialogo...). El original tachado y la propuesta en
    negrita a continuacion.
  - AZUL, comentario real de Word al margen: lo que exige detenerse
    (continuidad, historia comprobada, ambiguedad, logica narrativa...).
  - NARANJA, recomendacion: lo que la norma deja elegir pero afecta a la
    lectura (puntuacion opcional, grafia admitida pero incoherente, una frase
    que a primera lectura dice otra cosa). El fragmento en naranja con
    subrayado ondulado y la propuesta entre corchetes.
  - VIOLETA, sugerencia opcional: lo que puede o no cambiarse (cacofonia,
    repeticion cercana, redaccion, ritmo). El fragmento en violeta con subrayado
    punteado, la propuesta (si la hay) entre corchetes, y el motivo al margen.
  - al final hay una tabla resumen con una columna "Decision" para que el autor
    marque que acepta y que rechaza.

El cuerpo del documento se construye SIEMPRE con el texto de --fuente, nunca con
texto reescrito: el .docx no puede alterar el manuscrito ni por accidente.

Por defecto es estricto: si una marca no ancla, no escribe nada y explica cual
falla, para que se corrija el JSON y se vuelva a ejecutar.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_UNDERLINE
from docx.shared import Cm, Pt, RGBColor

RAYA = "\u2014"  # raya de dialogo

ROJO = RGBColor(0xC0, 0x00, 0x00)
AZUL = RGBColor(0x1F, 0x4E, 0x79)
VIOLETA = RGBColor(0x70, 0x30, 0xA0)  # distinguible del rojo tambien impreso y con daltonismo
# El naranja y el rojo son el par que peor se distingue con daltonismo, asi que
# el nivel no se apoya solo en el color: el rojo tacha, el naranja ondula.
NARANJA = RGBColor(0xC5, 0x5A, 0x11)
GRIS = RGBColor(0x59, 0x59, 0x59)

TIPOS_CORRECCION = {"correccion", "supresion"}
# Anotaciones: envuelven un tramo del texto sin tocarlo.
TIPOS_ANOTACION = {"comentario", "sugerencia", "recomendacion"}
# Las dos que ademas pintan el fragmento (naranja ondulado, violeta punteado).
TIPOS_MARCADAS = ("recomendacion", "sugerencia")
TIPOS = TIPOS_CORRECCION | TIPOS_ANOTACION

# Rojo: solo lo objetivo y crucial. 'lexico' NO esta aqui: cambiar una palabra
# por otra mejor es una preferencia, y las preferencias van en violeta.
CAT_CORRECCION = {
    "ortografia", "tilde", "puntuacion", "tipografia", "gramatica",
    "concordancia", "verbo", "preposicion", "conjuncion", "dialogo", "numero",
    "tratamiento",   # fuga de vosotros donde la variedad pide ustedes
    "nombre",        # grafia de un nombre, rango o referente ya establecido
    "omision",       # palabra omitida o duplicada por accidente
    "paronimo",      # confusion objetiva de palabras (infligir/infringir)
}
# Azul: lo que exige que el autor se detenga. Umbral alto.
CAT_COMENTARIO = {
    "continuidad", "cronologia", "personaje", "trama", "historia",
    "verosimilitud", "voz", "punto-de-vista", "claridad", "duda",
    "ambiguedad", "logica", "incertidumbre",
}
# Naranja: ni error ni capricho. Lo que la norma deja elegir (o admite de dos
# maneras) pero toca la ortografia o el sentido de la frase: el autor decide,
# pero decidiendo sobre algo que afecta a como se lee, no a como suena.
CAT_RECOMENDACION = {
    "puntuacion",  # coma, punto y coma o punto donde la norma admite los tres
    "grafia",      # variante admitida usada de dos maneras en la misma novela
    "sentido",     # correcta, pero a primera lectura dice otra cosa
    "gramatica",   # construccion que la norma tolera pero censura o deja opcional
}
# Violeta: opcional. Lo que el autor puede o no querer tocar, incluida la
# palabra que sonaria mejor. Nunca contra la voz, la oralidad o el lexico de la
# novela: eso no se marca en ningun color.
CAT_SUGERENCIA = {
    "cacofonia",   # sonidos que tropiezan, rimas y ecos involuntarios
    "repeticion",  # la misma palabra muy cerca, sin funcion retorica
    "redaccion",   # frase torpe, que obliga a releer
    "ritmo",       # frase o tramo que se arrastra o se atropella
    "lexico",      # una palabra mas precisa o que suena mejor: opcion, no correccion
    "reiteracion",       # una idea o un dato que ya se conto, en el capitulo o antes
    "sobreexplicacion",  # explicar lo que ya se mostro o el lector puede deducir
}
COLOR = {"correccion": ROJO, "supresion": ROJO, "comentario": AZUL,
         "recomendacion": NARANJA, "sugerencia": VIOLETA}
SUBRAYADO = {"recomendacion": WD_UNDERLINE.WAVY, "sugerencia": WD_UNDERLINE.DOTTED}
# Etiqueta del nivel. En el margen solo se rotulan los dos opcionales (al rojo y
# al azul los distingue el color y la forma); en el cuerpo se rotulan los cuatro,
# porque ahi la nota va suelta y sin ella no se sabe de que nivel es.
PREFIJO = {"recomendacion": "RECOMENDACIÓN", "sugerencia": "SUGERENCIA"}
PREFIJO_INLINE = {**PREFIJO, "correccion": "CORRECCIÓN", "supresion": "SUPRESIÓN",
                  "comentario": "COMENTARIO"}
# Nombre del nivel, para el recuento por categoria de la portada: 'puntuacion' y
# 'gramatica' viven en dos niveles, asi que sin el nombre el recuento enganaria.
NIVEL = {"correccion": "rojo", "supresion": "rojo", "comentario": "azul",
         "recomendacion": "naranja", "sugerencia": "violeta"}


class ErrorDeMarcas(Exception):
    pass


# ---------------------------------------------------------------- utilidades

def localizar(texto: str, buscar: str, ocurrencia: int) -> tuple[int, int]:
    """Devuelve (inicio, fin) de la ocurrencia n-esima de `buscar` en `texto`."""
    if not buscar:
        raise ErrorDeMarcas("'buscar' vacio")
    pos = -1
    for _ in range(ocurrencia):
        pos = texto.find(buscar, pos + 1)
        if pos == -1:
            total = texto.count(buscar)
            raise ErrorDeMarcas(
                f"no se encuentra la ocurrencia {ocurrencia} de {buscar!r} "
                f"(aparece {total} vez/veces en el parrafo)"
            )
    return pos, pos + len(buscar)


# La norma (Ortografia de la RAE, 2010) admite coma, punto y coma o punto entre
# oraciones yuxtapuestas: canjearlos es preferencia del autor, no correccion. El
# *comma splice* es una falta del ingles, no del espanol.
CANJES_OPCIONALES = ({",", ";"}, {",", "."}, {";", "."})


def canje_de_yuxtaposicion(buscar: str, propuesta: str) -> bool:
    """True si el unico cambio entre los dos es canjear , ; y . entre si.

    Se exceptua la puntuacion de dialogo, donde la raya manda y si es normativa.
    """
    if not buscar or not propuesta or RAYA in buscar or RAYA in propuesta:
        return False

    def plano(s: str) -> str:
        return s.replace(";", ",").replace(".", ",").lower()

    if buscar == propuesta or plano(buscar) != plano(propuesta):
        return False
    return any({a, b} in CANJES_OPCIONALES for a, b in zip(buscar, propuesta) if a != b)


def etiqueta(categoria: str) -> str:
    return categoria.replace("-", " ").upper()


# ------------------------------------------------------------ preparar marcas

def parrafos_cerrados(cambios: dict) -> set[int]:
    """Parrafos donde una ronda posterior a la primera ya no busca violetas.

    Son los que el autor no ha tocado desde la ronda anterior y no lindan con uno
    tocado: sus sugerencias ya tuvieron su ronda. Una nueva ahi no es un hallazgo,
    es otro gusto, y por eso vuelven cosas distintas en cada pasada.
    """
    tocados = set(cambios.get("modificados", [])) | set(cambios.get("nuevos", []))
    abiertos = {i + d for i in tocados for d in (-1, 0, 1)}
    return {f["id"] for f in cambios.get("parrafos", [])
            if f.get("estado") == "igual" and f["id"] not in abiertos}


def marca_anterior(carpeta: Path | None, previa: str) -> dict | None:
    """La marca 'vK#n' tal como quedo en el sidecar de la ronda K, si esta en la carpeta."""
    m = re.fullmatch(r"v(\d+)#(\d+)", previa or "")
    if not m or carpeta is None:
        return None
    for sidecar in carpeta.glob(f"*-v{m.group(1)}.resueltas.json"):
        try:
            datos = json.loads(sidecar.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        return next((x for x in datos.get("marcas", []) if x.get("n") == int(m.group(2))), None)
    return None


def preparar(fuente: dict, marcas_json: dict, avisos: list[str],
             tolerante: bool = False, cerrados: set[int] | None = None,
             carpeta: Path | None = None) -> dict[int, list[dict]]:
    """Valida las marcas y las agrupa por parrafo, resueltas a offsets.

    Estricto por defecto: cualquier marca invalida aborta. Con `tolerante`, las
    marcas invalidas (y la segunda de cada par que se solapa) se omiten y se
    reportan en `avisos`; las validas se pintan igual.
    """
    por_id = {p["id"]: p for p in fuente["parrafos"]}
    errores: list[str] = []
    marcas: list[dict] = []

    for i, bruta in enumerate(marcas_json.get("marcas", []), start=1):
        ref = f"marcas[{i}]"
        tipo = str(bruta.get("tipo", "")).strip().lower()
        if tipo not in TIPOS:
            errores.append(f"{ref}: tipo invalido {tipo!r} (usa: {', '.join(sorted(TIPOS))})")
            continue
        pid = bruta.get("parrafo")
        if pid not in por_id:
            errores.append(f"{ref}: el parrafo {pid!r} no existe en la fuente "
                           f"(rango valido 1-{fuente['meta']['total_parrafos']})")
            continue
        parrafo = por_id[pid]
        categoria = str(bruta.get("categoria", "")).strip().lower()
        if not categoria:
            errores.append(f"{ref}: falta 'categoria'")
            continue
        # Guardarrail del rojo: lista PERMITIDA, no prohibida. Todo lo que va en
        # rojo (correccion o supresion) tiene que ser de una categoria objetiva;
        # una categoria inventada o de criterio no entra, ni como aviso.
        if tipo in TIPOS_CORRECCION and categoria not in CAT_CORRECCION:
            if categoria in CAT_SUGERENCIA or categoria == "estilo":
                destino = "es una preferencia: va como sugerencia opcional (tipo 'sugerencia', violeta)"
            elif categoria in CAT_RECOMENDACION:
                destino = ("la norma admite mas de una opcion ahi: va como recomendacion "
                           "(tipo 'recomendacion', naranja)")
            elif categoria in CAT_COMENTARIO:
                destino = "exige criterio: va como comentario (tipo 'comentario', azul)"
            else:
                destino = "no es una categoria objetiva conocida"
            errores.append(
                f"{ref}: una {tipo} en rojo no puede ser de categoria '{categoria}': {destino}. "
                f"Categorias de rojo: {', '.join(sorted(CAT_CORRECCION))}. "
                f"Ver criterios-correccion.md, principio rector."
            )
            continue
        if tipo == "recomendacion" and categoria not in CAT_RECOMENDACION:
            errores.append(
                f"{ref}: una recomendacion no puede ser de categoria '{categoria}'. Categorias de "
                f"recomendacion: {', '.join(sorted(CAT_RECOMENDACION))}. El naranja es para lo que "
                f"la norma deja elegir pero afecta a la lectura. "
                + ("Lo que una norma resuelve va en rojo (correccion)."
                   if categoria in CAT_CORRECCION else
                   "Lo que suena mejor va en violeta (sugerencia); lo que exige detenerse, en azul.")
            )
            continue
        if tipo == "sugerencia" and categoria not in CAT_SUGERENCIA:
            errores.append(
                f"{ref}: una sugerencia no puede ser de categoria '{categoria}'. Categorias de "
                f"sugerencia: {', '.join(sorted(CAT_SUGERENCIA))}. "
                + ("Si la norma deja elegir pero afecta a la lectura, va en naranja "
                   "(tipo 'recomendacion')."
                   if categoria in CAT_RECOMENDACION else
                   "Lo objetivo va en rojo (correccion); lo que exige detenerse, en azul (comentario)."
                   if categoria in CAT_CORRECCION | CAT_COMENTARIO else
                   "Si es cambiar una palabra por otra mejor, la categoria es 'lexico'.")
            )
            continue
        if tipo == "comentario" and categoria in CAT_SUGERENCIA:
            errores.append(
                f"{ref}: '{categoria}' es opcional para el autor: va como 'sugerencia' (violeta), "
                f"no como comentario en azul, que es para lo que exige detenerse."
            )
            continue
        if tipo == "comentario" and categoria not in CAT_COMENTARIO:
            avisos.append(f"{ref}: categoria '{categoria}' no es de las habituales para un comentario")

        buscar = bruta.get("buscar")
        try:
            if buscar:
                inicio, fin = localizar(parrafo["texto"], buscar, int(bruta.get("ocurrencia", 1)))
            elif tipo in TIPOS_ANOTACION:
                inicio, fin = 0, len(parrafo["texto"])  # nota a todo el parrafo
            else:
                raise ErrorDeMarcas("una correccion o supresion necesita 'buscar'")
        except ErrorDeMarcas as exc:
            errores.append(f"{ref} (parrafo {pid}): {exc}")
            continue

        if tipo == "correccion" and not str(bruta.get("propuesta", "")).strip():
            errores.append(f"{ref}: una correccion necesita 'propuesta' "
                           f"(para borrar sin sustituir usa tipo 'supresion')")
            continue
        # Guardarrail del punto y coma: en rojo solo va la puntuacion normativa.
        # Donde la norma admite coma, punto y coma o punto, elige el autor.
        propuesta_txt = str(bruta.get("propuesta", ""))
        if tipo in TIPOS_CORRECCION and ";" in propuesta_txt and ";" not in (buscar or ""):
            errores.append(
                f"{ref}: una correccion en rojo no puede introducir un punto y coma "
                f"({buscar!r} -> {propuesta_txt!r}). Entre oraciones yuxtapuestas la norma "
                f"admite coma, punto y coma o punto, asi que elige el autor. Si la frase es "
                f"larga, lleva comas dentro y obliga a releer, va como 'recomendacion' (naranja, "
                f"categoria 'puntuacion'); si no, no va. Si lo que corriges es puntuacion "
                f"de dialogo, el anclaje tiene que incluir la raya: ahi si es normativa. "
                f"Ver criterios-correccion.md, apartado 3, Puntuacion."
            )
            continue
        if tipo in TIPOS_CORRECCION and canje_de_yuxtaposicion(buscar or "", propuesta_txt):
            errores.append(
                f"{ref}: canjear {buscar!r} por {propuesta_txt!r} no es un error: entre "
                f"oraciones yuxtapuestas la coma, el punto y coma y el punto son las tres "
                f"opciones que la norma deja al autor. Si la frase obliga a releer, va como "
                f"'recomendacion' (naranja, categoria 'puntuacion'); si no, no va. "
                f"Ver criterios-correccion.md, apartado 3, Puntuacion."
            )
            continue
        if tipo == "sugerencia" and cerrados and pid in cerrados:
            errores.append(
                f"{ref}: sugerencia nueva en el parrafo {pid}, que no ha cambiado desde la ronda "
                f"anterior. Las violetas de un texto ya revisado tuvieron su ronda: en las "
                f"siguientes solo se buscan en lo que el autor ha tocado y sus vecinos. Si el "
                f"autor pide sugerencias nuevas en todo el capitulo, usa --violeta-todo."
            )
            continue
        # Replica: pubia puede rebatir una vez el rechazo del autor; despues, la
        # ultima palabra es del autor y la marca no vuelve.
        previa = str(bruta.get("previa", "")).strip()
        replica = str(bruta.get("replica", "")).strip()
        if replica and not previa:
            errores.append(f"{ref}: una 'replica' contesta a un rechazo de una ronda anterior: "
                           f"necesita 'previa' (p. ej. \"v1#7\")")
            continue
        anterior = marca_anterior(carpeta, previa)
        if anterior and str(anterior.get("replica", "")).strip():
            errores.append(f"{ref}: la marca {previa} ya fue una replica. El autor la volvio a "
                           f"rechazar o la dejo estar: tiene la ultima palabra y no se marca mas. "
                           f"Va a biblia/decisiones.md como regla.")
            continue
        if tipo == "comentario" and not str(bruta.get("texto", "")).strip():
            errores.append(f"{ref}: un comentario necesita 'texto'")
            continue
        if tipo in TIPOS_MARCADAS and not str(bruta.get("nota", "")).strip():
            errores.append(f"{ref}: una {tipo} necesita 'nota': el motivo es lo que le "
                           f"permite al autor decidir si la quiere")
            continue

        nota, texto = bruta.get("nota", ""), bruta.get("texto", "")
        if replica:
            linea = f"Réplica a tu «no» en {previa}: {replica}"
            if tipo == "comentario":
                texto = f"{texto}\n{linea}"
            else:
                nota = f"{nota}\n{linea}" if str(nota).strip() else linea
        marcas.append({
            "ref": ref,
            "tipo": tipo,
            "parrafo": pid,
            "categoria": categoria,
            "inicio": inicio,
            "fin": fin,
            "anclada": bool(buscar),
            "buscar": buscar or parrafo["texto"],
            "propuesta": bruta.get("propuesta", ""),
            "nota": nota,
            "texto": texto,
            "previa": previa,
            "replica": replica,
        })

    if errores and not tolerante:
        raise ErrorDeMarcas("\n".join(errores))
    avisos.extend(f"OMITIDA {e}" for e in errores)

    marcas.sort(key=lambda m: (m["parrafo"], m["inicio"], 0 if m["tipo"] in TIPOS_CORRECCION else 1))

    # Las correcciones de un mismo parrafo no pueden solaparse entre si. Se
    # comprueba antes de numerar, para que la numeracion #n que ve el autor no
    # tenga huecos cuando el modo tolerante descarta alguna.
    choques: list[str] = []
    descartadas: set[int] = set()
    ultima: dict[int, dict] = {}
    for m in marcas:
        if m["tipo"] not in TIPOS_CORRECCION:
            continue
        a = ultima.get(m["parrafo"])
        if a is not None and m["inicio"] < a["fin"]:
            choques.append(
                f"parrafo {m['parrafo']}: {a['ref']} ({a['buscar']!r}) y {m['ref']} "
                f"({m['buscar']!r}) se solapan; separa los anclajes"
            )
            descartadas.add(id(m))
            continue
        ultima[m["parrafo"]] = m
    if choques and not tolerante:
        raise ErrorDeMarcas("\n".join(choques))
    avisos.extend(f"OMITIDA {c} (se conserva la primera)" for c in choques)
    marcas = [m for m in marcas if id(m) not in descartadas]

    # Balance del punto y coma: el autor pidio expresamente no abusar de el, asi
    # que un capitulo lleno de sugerencias que lo proponen avisa.
    semis = [m for m in marcas if m["tipo"] in TIPOS_MARCADAS
             and ";" in str(m["propuesta"]) and ";" not in m["buscar"]]
    if len(semis) > 3:
        avisos.append(
            f"{len(semis)} marcas proponen punto y coma en el mismo capitulo. "
            f"No se propone por defecto: quedate con las frases largas, con comas dentro, "
            f"que de verdad obligan a releer, y prefiere el punto cuando baste "
            f"(criterios-correccion.md, apartado 3)."
        )

    agrupadas: dict[int, list[dict]] = {}
    for n, m in enumerate(marcas, start=1):
        m["n"] = n
        agrupadas.setdefault(m["parrafo"], []).append(m)

    return agrupadas


# ------------------------------------------------------------------ render

def estilo_base(doc: Document, tipografia: str = "Times New Roman", cuerpo: float = 11) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = tipografia
    normal.font.size = Pt(cuerpo)
    normal.paragraph_format.space_after = Pt(10)
    normal.paragraph_format.line_spacing = 1.4
    for seccion in doc.sections:
        seccion.top_margin = Cm(2.5)
        seccion.bottom_margin = Cm(2.5)
        seccion.left_margin = Cm(2.5)
        seccion.right_margin = Cm(4.0)  # aire para los comentarios del margen


def nota_inline(doc: Document, marca: dict, cuerpo: str, cita: str) -> None:
    """Comentario en el cuerpo del documento, citando la frase exacta.

    Formato heredado de la revision conservadora: cursiva, mas pequeno y
    visualmente separado del texto del autor, en el color de su nivel.
    """
    color = COLOR[marca["tipo"]]
    prefijo = PREFIJO_INLINE.get(marca["tipo"], "COMENTARIO")
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(1.0)
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.first_line_indent = Cm(0)
    cab = par.add_run(f"{prefijo} #{marca['n']} {etiqueta(marca['categoria'])}")
    cab.bold = True
    cab.italic = True
    cab.font.size = Pt(9)
    cab.font.color.rgb = color
    resto = par.add_run(f" — sobre «{recorta(cita, 110)}»: {cuerpo}")
    resto.italic = True
    resto.font.size = Pt(9)
    resto.font.color.rgb = color


def numero_al_margen(p, n: int) -> None:
    """Numero del parrafo en el margen izquierdo, pequeno y gris.

    Es el `id` de la fuente: el mismo de la columna «Párr.» de la tabla final y
    el que usan las marcas, para que el autor pueda decir «el párrafo 42». Va
    fuera de la caja de texto (sangria negativa y un tabulador que devuelve la
    primera linea a su sangria de siempre), asi que no altera la composicion.
    """
    formato = p.paragraph_format
    formato.first_line_indent = Cm(-1.2)
    formato.tab_stops.add_tab_stop(Cm(0.8))
    run = p.add_run(f"{n}\t")
    run.font.size = Pt(7)
    run.font.color.rgb = GRIS


def parrafo_marcado(doc: Document, parrafo: dict, grupo: list[dict], revisor: str,
                    iniciales: str, avisos: list[str], modo: str = "margen",
                    numerar: bool = True) -> None:
    texto = parrafo["texto"]
    tipo_p = parrafo["tipo"]

    p = doc.add_paragraph()
    if tipo_p == "titulo":
        p.paragraph_format.space_before = Pt(18)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        texto = texto.lstrip("# ").strip()
    elif tipo_p == "separador":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Cm(0.8)
        if numerar:
            numero_al_margen(p, parrafo["id"])

    correcciones = [m for m in grupo if m["tipo"] in TIPOS_CORRECCION]
    # Las anotaciones se anclan igual: envuelven tramos del texto sin tocarlo.
    comentarios = [m for m in grupo if m["tipo"] in TIPOS_ANOTACION]
    # Recomendaciones y sugerencias pintan ademas el fragmento. Si las dos
    # cubren el mismo tramo manda la naranja, que es el nivel mas alto.
    marcadas = sorted((m for m in comentarios if m["tipo"] in TIPOS_MARCADAS),
                      key=lambda m: TIPOS_MARCADAS.index(m["tipo"]))

    # Un anclaje no puede partir una correccion: se ensancha.
    for c in comentarios:
        for corr in correcciones:
            if corr["inicio"] < c["inicio"] < corr["fin"]:
                avisos.append(f"#{c['n']}: anclaje ampliado para no partir la correccion #{corr['n']}")
                c["inicio"] = corr["inicio"]
            if corr["inicio"] < c["fin"] < corr["fin"]:
                avisos.append(f"#{c['n']}: anclaje ampliado para no partir la correccion #{corr['n']}")
                c["fin"] = corr["fin"]

    cortes = {0, len(texto)}
    for m in grupo:
        cortes.add(m["inicio"])
        cortes.add(m["fin"])
    cortes = sorted(c for c in cortes if 0 <= c <= len(texto))

    por_corregir = {(m["inicio"], m["fin"]): m for m in correcciones}
    tramos: list[tuple[int, int, list]] = []  # (inicio, fin, runs)
    pendientes: list[tuple[dict, str, str]] = []  # (marca, cuerpo, cita) para modo inline

    for ini, fin in zip(cortes, cortes[1:]):
        if ini == fin:
            continue
        marca = por_corregir.get((ini, fin))
        if marca is None:
            run = p.add_run(texto[ini:fin])
            if tipo_p == "titulo":
                run.bold = True
                run.font.size = Pt(14)
            elif tipo_p == "separador":
                run.font.color.rgb = GRIS
            # Fragmento de una marca anclada a una frase (no al parrafo entero):
            # naranja ondulado o violeta punteado, sin tachar nada.
            cubre = next((mk for mk in marcadas if mk["anclada"]
                          and mk["inicio"] <= ini and fin <= mk["fin"]), None)
            if cubre is not None:
                run.font.color.rgb = COLOR[cubre["tipo"]]
                run.font.underline = SUBRAYADO[cubre["tipo"]]
            runs = [run]
            # La propuesta, entre corchetes, justo detras y en su color.
            for mk in marcadas:
                if mk["anclada"] and mk["fin"] == fin and mk["propuesta"]:
                    prop = p.add_run(f" [{mk['propuesta']}]")
                    prop.italic = True
                    prop.font.color.rgb = COLOR[mk["tipo"]]
                    runs.append(prop)
            tramos.append((ini, fin, runs))
            continue

        viejo = p.add_run(texto[ini:fin])
        viejo.font.strike = True
        viejo.font.color.rgb = ROJO
        runs = [viejo]
        if marca["tipo"] == "correccion":
            nuevo = p.add_run(" " + marca["propuesta"])
            nuevo.bold = True
            nuevo.font.color.rgb = ROJO
            runs.append(nuevo)
        for mk in marcadas:  # una marca ensanchada que acaba aqui
            if mk["anclada"] and mk["fin"] == fin and mk["propuesta"]:
                prop = p.add_run(f" [{mk['propuesta']}]")
                prop.italic = True
                prop.font.color.rgb = COLOR[mk["tipo"]]
                runs.append(prop)
        tramos.append((ini, fin, runs))

        if marca["nota"]:
            cuerpo = f"{marca['nota']}"
            if marca["tipo"] == "correccion":
                cuerpo += f"  [propuesta: {marca['propuesta']}]"
            if modo in ("margen", "ambos"):
                comentar(doc, runs, marca, cuerpo, revisor, iniciales)
            pendientes.append((marca, cuerpo, texto[ini:fin]))

    for c in comentarios:
        dentro = [t for t in tramos if t[0] >= c["inicio"] and t[1] <= c["fin"]]
        if not dentro:
            dentro = tramos or [(0, 0, [p.add_run("")])]
        runs = dentro[0][2] + dentro[-1][2]
        if c["tipo"] in TIPOS_MARCADAS:
            etiq = "propuesta recomendada" if c["tipo"] == "recomendacion" else "propuesta opcional"
            cuerpo = c["nota"] + (f"  [{etiq}: {c['propuesta']}]" if c["propuesta"] else "")
        else:
            cuerpo = c["texto"]
        if modo in ("margen", "ambos"):
            comentar(doc, runs, c, cuerpo, revisor, iniciales)
        pendientes.append((c, cuerpo, texto[c["inicio"]:c["fin"]]))

    if modo in ("inline", "ambos"):
        for marca, cuerpo, cita in sorted(pendientes, key=lambda x: x[0]["n"]):
            nota_inline(doc, marca, cuerpo, cita)


def comentar(doc: Document, runs: list, marca: dict, cuerpo: str, revisor: str, iniciales: str) -> None:
    comentario = doc.add_comment([runs[0], runs[-1]], text="", author=revisor, initials=iniciales)
    par = comentario.paragraphs[0] if comentario.paragraphs else comentario.add_paragraph()
    color = COLOR[marca["tipo"]]
    prefijo = (PREFIJO[marca["tipo"]] + " · ") if marca["tipo"] in PREFIJO else ""
    cab = par.add_run(f"#{marca['n']} {prefijo}{etiqueta(marca['categoria'])}")
    cab.bold = True
    cab.font.color.rgb = color
    resto = par.add_run(f" — {cuerpo}")
    resto.font.color.rgb = color


def portada(doc: Document, fuente: dict, marcas_json: dict, agrupadas: dict, revisor: str) -> None:
    meta_f = fuente["meta"]
    meta_m = marcas_json.get("meta", {})
    todas = [m for g in agrupadas.values() for m in g]

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("Revisión PUBIA")
    r.bold = True
    r.font.size = Pt(20)

    st = doc.add_paragraph()
    st.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = st.add_run(" · ".join(x for x in [
        meta_m.get("novela", ""),
        meta_m.get("autor", ""),
        meta_m.get("capitulo") or meta_f.get("titulo", ""),
        meta_m.get("revision", "v1"),
        meta_m.get("fecha") or date.today().isoformat(),
    ] if x))
    rs.font.size = Pt(11)
    rs.font.color.rgb = GRIS

    tabla = doc.add_table(rows=0, cols=2)
    tabla.style = "Table Grid"
    correcciones = [m for m in todas if m["tipo"] in TIPOS_CORRECCION]
    comentarios = [m for m in todas if m["tipo"] == "comentario"]
    recomendaciones = [m for m in todas if m["tipo"] == "recomendacion"]
    sugerencias = [m for m in todas if m["tipo"] == "sugerencia"]
    palabras = meta_f.get("total_palabras", 0) or 1
    filas = [
        ("Palabras revisadas", f"{meta_f.get('total_palabras', 0)} en {meta_f.get('total_parrafos', 0)} párrafos"),
        ("Correcciones en rojo", str(len(correcciones))),
        ("Comentarios en azul", str(len(comentarios))),
        ("Recomendaciones en naranja", str(len(recomendaciones))),
        ("Sugerencias opcionales en violeta", str(len(sugerencias))),
        ("Densidad", f"{len(todas) * 1000 / palabras:.1f} marcas por 1000 palabras"),
        ("Fuente", ", ".join(d["nombre"] for d in meta_f.get("documentos", []))),
        ("Huella del texto revisado", meta_f.get("sha256", "")[:16]),
    ]
    for (nivel, cat), grupo in sorted(agrupar_por_categoria(todas).items()):
        filas.append((f"  · {etiqueta(cat).lower()} ({nivel})", str(len(grupo))))
    for clave, valor in filas:
        fila = tabla.add_row().cells
        fila[0].text = clave
        fila[1].text = valor
        for par in fila[0].paragraphs:
            for run in par.runs:
                run.font.size = Pt(9)
        for par in fila[1].paragraphs:
            for run in par.runs:
                run.font.size = Pt(9)

    doc.add_paragraph()
    ley = doc.add_paragraph()
    for texto, color, negrita in [
        ("Cómo leer este documento. ", None, True),
        ("En rojo", ROJO, True),
        (", correcciones directas: solo el error objetivo (ortografía, gramática, concordancia de género "
         "y número, puntuación y rayas de diálogo, tratamiento, grafía de un nombre ya establecido). El "
         "original queda tachado y la propuesta va en rojo y negrita. ", None, False),
        ("En azul", AZUL, True),
        (", observaciones que merecen que te detengas: continuidad, verosimilitud histórica comprobada, "
         "ambigüedad real, lógica narrativa, caracterización. ", None, False),
        ("En naranja", NARANJA, True),
        (", recomendaciones: lo que la norma deja elegir pero afecta a como se lee (puntuación "
         "opcional entre oraciones, una grafía admitida que la novela usa de dos maneras, una frase "
         "correcta que a primera lectura dice otra cosa). El fragmento va subrayado en ondulado; "
         "decides tú, pero decides sobre la claridad, no sobre el gusto. ", None, False),
        ("En violeta", VIOLETA, True),
        (", sugerencias opcionales: cacofonías, repeticiones cercanas, redacción, ritmo, la palabra que "
         "podría sonar mejor, ideas que ya se contaron y explicaciones de más. El fragmento va subrayado en punteado y la propuesta, si la hay, entre "
         "corchetes; puedes tomarla o dejarla. Cada marca lleva un número que coincide con la tabla final. "
         "El número gris del margen izquierdo es el del párrafo (columna «Párr.» de la tabla).",
         None, False),
    ]:
        run = ley.add_run(texto)
        run.bold = negrita
        run.font.size = Pt(9.5)
        if color is not None:
            run.font.color.rgb = color

    av = doc.add_paragraph()
    rav = av.add_run(
        f"Este documento no sustituye al manuscrito: es una propuesta de {revisor}. "
        "Nada se ha aplicado en Scrivener; las correcciones las decides y las haces tú."
    )
    rav.italic = True
    rav.font.size = Pt(9.5)
    rav.font.color.rgb = GRIS

    if meta_m.get("notas"):
        nota = doc.add_paragraph()
        rn = nota.add_run(str(meta_m["notas"]))
        rn.font.size = Pt(9.5)
        rn.font.color.rgb = GRIS


def agrupar_por_categoria(marcas: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """Agrupa por (nivel, categoria): 'puntuacion' en rojo y en naranja no son lo mismo."""
    salida: dict[tuple[str, str], list[dict]] = {}
    for m in marcas:
        salida.setdefault((NIVEL[m["tipo"]], m["categoria"]), []).append(m)
    return salida


def recorta(texto: str, limite: int = 90) -> str:
    texto = " ".join(texto.split())
    return texto if len(texto) <= limite else texto[: limite - 1] + "…"


def texto_derecha(m: dict) -> str:
    """La columna 'Propuesta o comentario' de la tabla y del resumen."""
    nota = f"  ({m['nota']})" if m["nota"] else ""
    if m["tipo"] == "correccion":
        return f"→ {m['propuesta']}{nota}"
    if m["tipo"] == "supresion":
        return f"suprimir{nota}"
    if m["tipo"] == "recomendacion":
        return (f"recomendado: → {m['propuesta']}{nota}" if m["propuesta"]
                else f"recomendado: {m['nota']}")
    if m["tipo"] == "sugerencia":
        return (f"opcional: → {m['propuesta']}{nota}" if m["propuesta"]
                else f"opcional: {m['nota']}")
    return m["texto"]


def tabla_resumen(doc: Document, agrupadas: dict) -> None:
    todas = sorted((m for g in agrupadas.values() for m in g), key=lambda m: m["n"])
    if not todas:
        return
    doc.add_page_break()
    cab = doc.add_paragraph()
    rc = cab.add_run("Resumen de marcas")
    rc.bold = True
    rc.font.size = Pt(15)
    sub = doc.add_paragraph()
    rsub = sub.add_run("Anota tu decisión en la última columna. `pubia decisiones` recoge lo que rechaces "
                       "para no volver a marcarlo en las siguientes pasadas.")
    rsub.font.size = Pt(9)
    rsub.font.color.rgb = GRIS

    tabla = doc.add_table(rows=1, cols=6)
    tabla.style = "Table Grid"
    for celda, titulo in zip(tabla.rows[0].cells, ["#", "Párr.", "Categoría", "Texto afectado", "Propuesta o comentario", "Decisión"]):
        celda.text = titulo
        for par in celda.paragraphs:
            for run in par.runs:
                run.bold = True
                run.font.size = Pt(9)

    for m in todas:
        celdas = tabla.add_row().cells
        derecha = texto_derecha(m)
        valores = [str(m["n"]), str(m["parrafo"]), etiqueta(m["categoria"]).lower(),
                   recorta(m["buscar"], 70), recorta(derecha, 140), ""]
        for celda, valor in zip(celdas, valores):
            celda.text = valor
            for par in celda.paragraphs:
                for run in par.runs:
                    run.font.size = Pt(8.5)
                    if celda is celdas[2]:
                        run.font.color.rgb = COLOR[m["tipo"]]


def seccion_impresion(doc: Document, texto: str) -> None:
    """Seccion final, independiente de la correccion: la lectura como lector.

    No lleva marcas ni propuestas. Es la opinion franca sobre el capitulo.
    """
    doc.add_page_break()
    cab = doc.add_paragraph()
    rc = cab.add_run("Impresión como lector")
    rc.bold = True
    rc.font.size = Pt(15)
    aviso = doc.add_paragraph()
    ra = aviso.add_run("Esta sección no forma parte de la corrección.")
    ra.italic = True
    ra.font.size = Pt(9)
    ra.font.color.rgb = GRIS

    for bloque in [b.strip() for b in texto.split("\n\n") if b.strip()]:
        lineas = [l.strip() for l in bloque.splitlines() if l.strip()]
        # Una lista es un bloque de varias lineas, cada una su propia vineta;
        # un parrafo normal se une en una sola linea.
        if any(l.startswith(("- ", "* ")) for l in lineas):
            unidades = lineas
        else:
            unidades = [" ".join(" ".join(lineas).split())]
        for unidad in unidades:
            par = doc.add_paragraph()
            if unidad.startswith("#"):
                run = par.add_run(unidad.lstrip("# ").strip())
                run.bold = True
                par.paragraph_format.space_before = Pt(10)
            elif unidad.startswith(("- ", "* ")):
                par.style = doc.styles["List Bullet"]
                par.add_run(unidad[2:].strip())
            else:
                par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                par.add_run(unidad)


def resumen_markdown(fuente: dict, marcas_json: dict, agrupadas: dict, docx: Path) -> str:
    meta_m = marcas_json.get("meta", {})
    todas = sorted((m for g in agrupadas.values() for m in g), key=lambda m: m["n"])
    lineas = [
        f"# Revisión — {meta_m.get('capitulo') or fuente['meta'].get('titulo', '')}",
        "",
        f"- Documento: `{docx}`",
        f"- Revisión: {meta_m.get('revision', 'v1')} · {meta_m.get('fecha') or date.today().isoformat()}",
        f"- Texto: {fuente['meta'].get('total_palabras', 0)} palabras, huella `{fuente['meta'].get('sha256', '')[:16]}`",
        f"- Marcas: {len(todas)}",
        "",
        "| # | Párr. | Tipo | Categoría | Texto afectado | Propuesta o comentario | Decisión |",
        "|---|-------|------|-----------|----------------|------------------------|----------|",
    ]
    for m in todas:
        derecha = texto_derecha(m)
        celda = lambda t: recorta(t, 120).replace("|", "\\|")
        lineas.append(
            f"| {m['n']} | {m['parrafo']} | {m['tipo']} | {m['categoria']} | "
            f"{celda(m['buscar'])} | {celda(derecha)} |  |"
        )
    lineas.append("")
    return "\n".join(lineas)


# -------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description="Genera el .docx de revision anotada.")
    ap.add_argument("--fuente", required=True, help="JSON de leer_manuscrito.py")
    ap.add_argument("--marcas", required=True, help="JSON de marcas de revision")
    ap.add_argument("--salida", required=True, help="Ruta del .docx a generar")
    ap.add_argument("--resumen", help="Ruta opcional de un resumen .md de las marcas")
    ap.add_argument("--autor", default=None, help="Autor de los comentarios (por defecto 'pubia')")
    ap.add_argument("--comentarios", choices=["margen", "inline", "ambos"], default="margen",
                    help="margen: comentarios reales de Word (por defecto); inline: en el cuerpo, "
                         "en azul y cursiva citando la frase; ambos: las dos cosas")
    ap.add_argument("--impresion", help="Fichero de texto con la seccion final 'Impresion como lector'")
    ap.add_argument("--tipografia", default="Times New Roman", help="Fuente del cuerpo")
    ap.add_argument("--cuerpo", type=float, default=11, help="Tamano del cuerpo en puntos")
    ap.add_argument("--sin-numeros", action="store_true",
                    help="No numerar los parrafos en el margen izquierdo")
    ap.add_argument("--cambios", help="<id>-vN.cambios.json de comparar_versiones.py: en una ronda "
                                      "posterior a la primera, las violetas solo van en lo tocado")
    ap.add_argument("--violeta-todo", action="store_true",
                    help="Con --cambios, admitir violetas tambien en los parrafos sin tocar")
    ap.add_argument("--tolerante", action="store_true",
                    help="No abortar si una marca no ancla: la omite y la reporta")
    args = ap.parse_args()

    fuente = json.loads(Path(args.fuente).read_text(encoding="utf-8"))
    marcas_json = json.loads(Path(args.marcas).read_text(encoding="utf-8"))
    # El que firma los comentarios. No confundir con meta["autor"], que es el
    # autor de la novela y va en la portada.
    revisor = args.autor or marcas_json.get("meta", {}).get("revisor") or "pubia"
    iniciales = "".join(w[0] for w in revisor.split()[:2]).upper() or "PB"

    avisos: list[str] = []
    try:
        cerrados = None
        if args.cambios and not args.violeta_todo:
            cerrados = parrafos_cerrados(json.loads(Path(args.cambios).expanduser().read_text(encoding="utf-8")))
        agrupadas = preparar(fuente, marcas_json, avisos, tolerante=args.tolerante, cerrados=cerrados,
                             carpeta=Path(args.salida).expanduser().parent)
    except ErrorDeMarcas as exc:
        print("MARCAS INVÁLIDAS — no se ha generado nada:\n" + str(exc), file=sys.stderr)
        print("\nCorrige el JSON de marcas y vuelve a ejecutar "
              "(o usa --tolerante para omitir solo las marcas que fallan).", file=sys.stderr)
        return 1

    doc = Document()
    estilo_base(doc, args.tipografia, args.cuerpo)
    portada(doc, fuente, marcas_json, agrupadas, revisor)

    doc.add_page_break()

    documento_actual = None
    for parrafo in fuente["parrafos"]:
        if parrafo["documento"] != documento_actual and documento_actual is not None:
            doc.add_page_break()
        documento_actual = parrafo["documento"]
        parrafo_marcado(doc, parrafo, agrupadas.get(parrafo["id"], []), revisor, iniciales, avisos,
                        args.comentarios, numerar=not args.sin_numeros)

    tabla_resumen(doc, agrupadas)

    if args.impresion:
        ruta_imp = Path(args.impresion).expanduser()
        if not ruta_imp.exists():
            print(f"ERROR: no existe el fichero de impresion: {ruta_imp}", file=sys.stderr)
            return 2
        seccion_impresion(doc, ruta_imp.read_text(encoding="utf-8"))

    salida = Path(args.salida).expanduser()
    salida.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(salida))

    # Sidecar con las marcas ya ancladas y numeradas. Es el contrato con
    # pubia-decisiones: la numeracion #n depende de la posicion en el texto y
    # solo se conoce aqui, asi que se publica en lugar de recalcularse.
    resueltas = sorted((m for g in agrupadas.values() for m in g), key=lambda m: m["n"])
    sidecar = salida.with_suffix(".resueltas.json")
    sidecar.write_text(json.dumps({
        "meta": {**marcas_json.get("meta", {}),
                 "docx": str(salida),
                 "fuente": args.fuente,
                 "sha256_fuente": fuente["meta"].get("sha256", "")},
        "marcas": [{k: m[k] for k in ("n", "parrafo", "tipo", "categoria", "inicio", "fin",
                                      "buscar", "propuesta", "nota", "texto", "previa", "replica")}
                   for m in resueltas],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    total = sum(len(g) for g in agrupadas.values())
    print(f"OK  {salida}")
    cuenta = {t: sum(1 for g in agrupadas.values() for m in g if m["tipo"] in t)
              for t in (("correccion", "supresion"), ("comentario",),
                        ("recomendacion",), ("sugerencia",))}
    print(f"    marcas aplicadas: {total}  (rojo {cuenta[('correccion', 'supresion')]}, "
          f"azul {cuenta[('comentario',)]}, naranja {cuenta[('recomendacion',)]}, "
          f"violeta {cuenta[('sugerencia',)]})")
    print(f"    marcas resueltas: {sidecar}")
    print(f"    comentarios: {args.comentarios}"
          + ("  ·  con impresión como lector" if args.impresion else ""))
    if args.resumen:
        ruta = Path(args.resumen).expanduser()
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(resumen_markdown(fuente, marcas_json, agrupadas, salida), encoding="utf-8")
        print(f"    resumen: {ruta}")
    for aviso in avisos:
        print(f"    AVISO {aviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
