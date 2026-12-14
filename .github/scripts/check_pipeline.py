#!/usr/bin/env python3
"""Prueba de extremo a extremo de los scripts del plugin.

Lo que de verdad se puede romper en este repo no es un manifiesto: es que un
anclaje deje de resolver, que el sidecar de marcas resueltas cambie de forma o
que el guardarrail del rojo deje de disparar. Esto lo ejercita en cada PR.

Requiere python-docx y striprtf instalados (la CI los instala con pip).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SK = ROOT / "plugins" / "pubia" / "skills"
LEER = SK / "pubia-revisa" / "scripts" / "leer_manuscrito.py"
ANOTA = SK / "pubia-revisa" / "scripts" / "anota_docx.py"
DECIDE = SK / "pubia-decisiones" / "scripts" / "leer_decisiones.py"
ESTADO = SK / "pubia-biblia" / "scripts" / "estado_biblia.py"
COMPARA = SK / "pubia-revisa" / "scripts" / "comparar_versiones.py"
PUNTUA = SK / "pubia-revisa" / "scripts" / "revisar_puntuacion.py"
ESTREV = SK / "pubia-revisa" / "scripts" / "estado_revisiones.py"

CAPITULO = """# Capitulo 7 - El cafetal

Don Esteban cruzo el batey antes de que aclarara. El olor a cafe quemao le llego desde el rancho.

-Mi'jo, vengan aca -dijo-. ¿Vosotros sabeis lo que paso anoche?

El mayordomo habia dio orden de encerrar a los los peones en el almacen, pero nadie se habia movido.
"""

fallos: list[str] = []
hechas: list[str] = []


def corre(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *argv], capture_output=True, text=True)


def espera_exito(nombre: str, argv: list[str]) -> subprocess.CompletedProcess:
    r = corre(argv)
    if r.returncode != 0:
        fallos.append(f"{nombre}: esperaba exito y salio {r.returncode}\n{r.stderr.strip()}")
    else:
        hechas.append(nombre)
    return r


def espera_fallo(nombre: str, argv: list[str], en_stderr: str, no_debe_existir: Path) -> None:
    r = corre(argv)
    if r.returncode == 0:
        fallos.append(f"{nombre}: esperaba que fallara y salio 0")
    elif en_stderr.lower() not in r.stderr.lower():
        fallos.append(f"{nombre}: fallo, pero sin explicar '{en_stderr}'\n{r.stderr.strip()}")
    elif no_debe_existir.exists():
        fallos.append(f"{nombre}: fallo pero dejo escrito {no_debe_existir.name}")
    else:
        hechas.append(nombre)


with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    (t / "sync" / "Draft").mkdir(parents=True)
    (t / "sync" / "Draft" / "07-El-cafetal.txt").write_text(CAPITULO, encoding="utf-8")
    (t / "sync" / "Draft" / "08-La-carta.rtf").write_text(
        r"{\rtf1\ansi\deff0 Marta hab\'eda vuelto en tren.\par}", encoding="utf-8")
    (t / "sync" / "Notes").mkdir()
    (t / "sync" / "Notes" / "no-leer.txt").write_text("esto no debe aparecer\n", encoding="utf-8")

    fuente = t / "fuente.json"
    espera_exito("extraccion desde carpeta de sincronizacion",
                 [str(LEER), "--fuente", str(t / "sync"), "--salida", str(fuente)])

    if fuente.exists():
        d = json.loads(fuente.read_text(encoding="utf-8"))
        tipos = [p["tipo"] for p in d["parrafos"]]
        textos = " ".join(p["texto"] for p in d["parrafos"])
        if "no debe aparecer" in textos:
            fallos.append("extraccion: ha leido la carpeta Notes/, que debe ignorarse")
        elif "titulo" not in tipos or "dialogo" not in tipos:
            fallos.append(f"extraccion: no clasifica titulo/dialogo (tipos: {tipos})")
        elif "vuelto en tren" not in textos:
            fallos.append("extraccion: no ha decodificado el .rtf de Scrivener")
        elif d["meta"]["sha256"] == "":
            fallos.append("extraccion: sin huella sha256")
        else:
            hechas.append("clasificacion, orden del binder, .rtf y huella")

    def marcas(ruta: Path, lista: list[dict]) -> Path:
        ruta.write_text(json.dumps(
            {"meta": {"novela": "prueba", "capitulo": "cap 7", "revision": "v1"}, "marcas": lista},
            ensure_ascii=False), encoding="utf-8")
        return ruta

    buenas = marcas(t / "ok.json", [
        {"parrafo": 3, "tipo": "correccion", "buscar": "¿Vosotros sabeis lo que paso anoche?",
         "propuesta": "¿Ustedes saben lo que paso anoche?", "categoria": "tratamiento",
         "nota": "La variedad de la novela pide ustedes."},
        {"parrafo": 4, "tipo": "correccion", "buscar": "habia dio", "propuesta": "habia dado",
         "categoria": "verbo", "previa": "v0#9"},
        {"parrafo": 4, "tipo": "supresion", "buscar": "los ", "ocurrencia": 2,
         "categoria": "omision", "nota": "Articulo duplicado."},
        {"parrafo": 2, "tipo": "comentario", "buscar": "cafe quemao", "categoria": "continuidad",
         "texto": "En el cap. 4 el cafetal esta abandonado: no hay quien queme cafe."},
        {"parrafo": 2, "tipo": "comentario", "categoria": "claridad",
         "texto": "Comentario anclado a todo el parrafo."},
        {"parrafo": 2, "tipo": "sugerencia", "buscar": "antes de que aclarara",
         "propuesta": "antes del alba", "categoria": "cacofonia",
         "nota": "Tres -a- seguidas tropiezan al leerlo en voz alta."},
        {"parrafo": 4, "tipo": "recomendacion", "buscar": "almacen, pero nadie se habia movido",
         "propuesta": "almacen. Nadie se habia movido", "categoria": "puntuacion",
         "nota": "Son dos oraciones completas: la norma admite las dos, y con punto se lee sin "
                 "tropiezo. Tu decides."},
    ])
    impresion = t / "impresion.md"
    impresion.write_text("Primer parrafo de la impresion.\n\n- una vineta\n- otra vineta\n",
                         encoding="utf-8")
    docx = t / "cap-07-v1.docx"
    espera_exito("generacion del .docx",
                 [str(ANOTA), "--fuente", str(fuente), "--marcas", str(buenas),
                  "--salida", str(docx), "--resumen", str(t / "r.md"),
                  "--impresion", str(impresion)])

    sidecar = docx.with_suffix(".resueltas.json")
    if docx.exists():
        from docx import Document  # noqa: E402

        doc = Document(str(docx))
        comentarios = len(doc.comments)
        tachados = sum(1 for p in doc.paragraphs for r in p.runs if r.font.strike)
        vinetas = sum(1 for p in doc.paragraphs if p.style.name == "List Bullet")
        violeta = [r.text for p in doc.paragraphs for r in p.runs
                   if r.font.color.rgb is not None and str(r.font.color.rgb) == "7030A0"]
        punteado = [r.text for p in doc.paragraphs for r in p.runs
                    if r.font.underline is not None and r.font.underline is not True
                    and r.font.underline is not False and "DOTTED" in str(r.font.underline)]
        ondulado = [r.text for p in doc.paragraphs for r in p.runs
                    if r.font.underline is not None and r.font.underline is not True
                    and r.font.underline is not False and "WAVY" in str(r.font.underline)]
        naranja = [r.text for p in doc.paragraphs for r in p.runs
                   if r.font.color.rgb is not None and str(r.font.color.rgb) == "C55A11"]
        if comentarios != 6:
            fallos.append(f"docx: esperaba 6 comentarios reales de Word y hay {comentarios}")
        elif ondulado != ["almacen, pero nadie se habia movido"] or (
                " [almacen. Nadie se habia movido]" not in naranja):
            fallos.append(f"docx: la recomendacion no sale en naranja ondulado con su propuesta "
                          f"(ondulado {ondulado}, naranja {naranja})")
        elif punteado != ["antes de que aclarara"] or " [antes del alba]" not in violeta:
            fallos.append(f"docx: la sugerencia no sale en violeta punteado con su propuesta "
                          f"(punteado {punteado}, violeta {violeta})")
        elif tachados != 3:
            fallos.append(f"docx: esperaba 3 fragmentos tachados en rojo y hay {tachados}")
        elif vinetas != 2:
            fallos.append(f"docx: la impresion como lector no renderiza las vinetas ({vinetas})")
        elif not sidecar.exists():
            fallos.append("docx: no ha escrito el sidecar *.resueltas.json")
        elif [m["n"] for m in json.loads(sidecar.read_text(encoding="utf-8"))["marcas"]] != [1, 2, 3, 4, 5, 6, 7]:
            fallos.append("sidecar: la numeracion #n no es consecutiva por posicion")
        else:
            hechas.append("comentarios OOXML reales, rojo tachado, naranja ondulado, "
                          "violeta punteado, vinetas y sidecar")

        # Numero de parrafo al margen: el id de la fuente, en gris y pequeno,
        # en los parrafos de texto (no en titulos ni separadores).
        ids_texto = [str(p["id"]) for p in d["parrafos"] if p["tipo"] not in ("titulo", "separador")]
        numeros = [r.text.strip() for p in doc.paragraphs for r in p.runs[:1]
                   if r.text.endswith("\t") and r.font.color.rgb is not None
                   and str(r.font.color.rgb) == "595959"]
        if numeros != ids_texto:
            fallos.append(f"docx: los numeros de parrafo al margen no son los ids de la fuente "
                          f"({numeros} frente a {ids_texto})")
        else:
            hechas.append("numero de parrafo al margen igual al id de la fuente")

    espera_fallo("anclaje que no resuelve",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "mal.json", [
                      {"parrafo": 2, "tipo": "correccion", "buscar": "palabra que no existe",
                       "propuesta": "x", "categoria": "tilde"}])),
                  "--salida", str(t / "no.docx")],
                 "no se encuentra", t / "no.docx")

    espera_fallo("dos correcciones que se solapan",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "sol.json", [
                      {"parrafo": 4, "tipo": "correccion", "buscar": "habia dio orden",
                       "propuesta": "habia dado orden", "categoria": "verbo"},
                      {"parrafo": 4, "tipo": "correccion", "buscar": "habia dio",
                       "propuesta": "habia dado", "categoria": "verbo"}])),
                  "--salida", str(t / "no2.docx")],
                 "solapan", t / "no2.docx")

    # El principio rector, comprobado por la maquina: una preferencia de estilo
    # no puede entrar en rojo.
    espera_fallo("guardarrail del rojo: categoria de preferencia",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "lex.json", [
                      {"parrafo": 2, "tipo": "correccion", "buscar": "quemao",
                       "propuesta": "quemado", "categoria": "lexico"}])),
                  "--salida", str(t / "no3.docx")],
                 "preferencia", t / "no3.docx")

    # El guardarrail es una lista permitida: tampoco entra en rojo una supresion
    # por criterio ni una categoria inventada.
    espera_fallo("guardarrail del rojo: supresion por redaccion",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "sup.json", [
                      {"parrafo": 4, "tipo": "supresion", "buscar": ", pero nadie se habia movido",
                       "categoria": "redaccion"}])),
                  "--salida", str(t / "no4.docx")],
                 "preferencia", t / "no4.docx")
    espera_fallo("guardarrail del rojo: categoria inventada",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "inv.json", [
                      {"parrafo": 2, "tipo": "correccion", "buscar": "quemao",
                       "propuesta": "quemado", "categoria": "mejora"}])),
                  "--salida", str(t / "no5.docx")],
                 "no es una categoria objetiva", t / "no5.docx")

    # El punto y coma: la norma deja elegir entre coma, punto y coma y punto
    # entre oraciones yuxtapuestas, asi que el canje NO es rojo en ningun sentido.
    espera_fallo("rojo: la coma entre oraciones yuxtapuestas no es error",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "yx.json", [
                      {"parrafo": 4, "tipo": "correccion", "buscar": "almacen, pero",
                       "propuesta": "almacen; pero", "categoria": "puntuacion",
                       "nota": "Dos oraciones completas."}])),
                  "--salida", str(t / "no9.docx")],
                 "naranja", t / "no9.docx")
    espera_fallo("rojo: canjear el punto por coma entre oraciones tampoco",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "yp.json", [
                      {"parrafo": 2, "tipo": "correccion", "buscar": "aclarara. El olor",
                       "propuesta": "aclarara, el olor", "categoria": "puntuacion"}])),
                  "--salida", str(t / "no10.docx")],
                 "yuxtapuestas", t / "no10.docx")
    # ...pero la via violeta sigue abierta para la frase que obliga a releer.
    espera_exito("violeta: el punto y coma si cabe como sugerencia",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "ys.json", [
                      {"parrafo": 4, "tipo": "sugerencia", "buscar": "almacen, pero",
                       "propuesta": "almacen; pero", "categoria": "redaccion",
                       "nota": "La frase es larga y lleva comas dentro."}])),
                  "--salida", str(t / "ys.docx")])
    # Y si el capitulo se llena de ellas, avisa.
    r = espera_exito("violeta: avisa cuando se abusa del punto y coma",
                     [str(ANOTA), "--fuente", str(fuente),
                      "--marcas", str(marcas(t / "ym.json", [
                          {"parrafo": 2, "tipo": "sugerencia", "buscar": "batey antes",
                           "propuesta": "batey; antes", "categoria": "redaccion",
                           "nota": "Frase larga."},
                          {"parrafo": 2, "tipo": "sugerencia", "buscar": "quemao le",
                           "propuesta": "quemao; le", "categoria": "redaccion",
                           "nota": "Frase larga."},
                          {"parrafo": 4, "tipo": "sugerencia", "buscar": "almacen, pero",
                           "propuesta": "almacen; pero", "categoria": "redaccion",
                           "nota": "Frase larga."},
                          {"parrafo": 4, "tipo": "sugerencia", "buscar": "orden de",
                           "propuesta": "orden; de", "categoria": "redaccion",
                           "nota": "Frase larga."}])),
                      "--salida", str(t / "ym.docx")])
    if r.returncode == 0 and "AVISO" not in r.stdout:
        fallos.append(f"punto y coma: 4 sugerencias y ningun aviso de abuso\n{r.stdout}")

    # El naranja tiene su propia lista cerrada, y los otros niveles no la invaden.
    espera_fallo("naranja: categoria de otro nivel",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "nr.json", [
                      {"parrafo": 2, "tipo": "recomendacion", "buscar": "antes de que aclarara",
                       "propuesta": "antes del alba", "categoria": "cacofonia",
                       "nota": "Suena mejor."}])),
                  "--salida", str(t / "no11.docx")],
                 "una recomendacion no puede ser de categoria", t / "no11.docx")
    espera_fallo("naranja: una recomendacion sin motivo",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "ns.json", [
                      {"parrafo": 4, "tipo": "recomendacion", "buscar": "almacen, pero",
                       "propuesta": "almacen. Pero", "categoria": "puntuacion"}])),
                  "--salida", str(t / "no12.docx")],
                 "necesita 'nota'", t / "no12.docx")
    # La grafia admitida pero incoherente es naranja, no violeta ni rojo.
    espera_fallo("naranja: la grafia no es sugerencia violeta",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "ng.json", [
                      {"parrafo": 2, "tipo": "sugerencia", "buscar": "batey",
                       "propuesta": "bateyes", "categoria": "grafia",
                       "nota": "La novela escribe las dos."}])),
                  "--salida", str(t / "no13.docx")],
                 "naranja", t / "no13.docx")
    espera_fallo("naranja: el sentido de la frase no es correccion en rojo",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "nd.json", [
                      {"parrafo": 4, "tipo": "correccion", "buscar": "nadie se habia movido",
                       "propuesta": "ninguno se habia movido", "categoria": "sentido",
                       "nota": "A primera lectura parece otra cosa."}])),
                  "--salida", str(t / "no14.docx")],
                 "recomendacion", t / "no14.docx")

    # Las conjunciones tienen su categoria de rojo: *y* ante *i-* es *e*.
    espera_exito("rojo: conjuncion",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "cj.json", [
                      {"parrafo": 4, "tipo": "correccion", "buscar": "encerrar a",
                       "propuesta": "encerrar a", "categoria": "conjuncion",
                       "nota": "Prueba de categoria."}])),
                  "--salida", str(t / "cj.docx")])

    # Reiteracion y sobreexplicacion: sugerencias violetas, y nunca en azul.
    espera_exito("violeta: reiteracion y sobreexplicacion",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "rs.json", [
                      {"parrafo": 4, "tipo": "sugerencia", "buscar": "pero nadie se habia movido",
                       "categoria": "reiteracion",
                       "nota": "Ya se dijo en el parrafo 2 que nadie se movia."},
                      {"parrafo": 2, "tipo": "sugerencia", "buscar": "El olor a cafe quemao le llego",
                       "categoria": "sobreexplicacion",
                       "nota": "La frase anterior ya lo muestra."}])),
                  "--salida", str(t / "rs.docx")])
    espera_fallo("violeta: la reiteracion no va en azul",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "ra.json", [
                      {"parrafo": 4, "tipo": "comentario", "buscar": "pero nadie se habia movido",
                       "categoria": "reiteracion", "texto": "Ya se dijo."}])),
                  "--salida", str(t / "ra.docx")],
                 "sugerencia", t / "ra.docx")

    # Tercer nivel: lo opcional va en violeta y solo con sus categorias.
    # La palabra que suena mejor es violeta: se acepta como sugerencia...
    espera_exito("violeta: la palabra que suena mejor es sugerencia",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "lx.json", [
                      {"parrafo": 4, "tipo": "sugerencia", "buscar": "encerrar",
                       "propuesta": "recluir", "categoria": "lexico",
                       "nota": "Mas preciso para peones en un almacen."}])),
                  "--salida", str(t / "lx.docx")])
    # ...pero una categoria que no es de ningun nivel no se pinta.
    espera_fallo("violeta: categoria inventada",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "sl.json", [
                      {"parrafo": 2, "tipo": "sugerencia", "buscar": "batey",
                       "propuesta": "patio", "categoria": "estilo", "nota": "Suena mejor."}])),
                  "--salida", str(t / "no6.docx")],
                 "no puede ser de categoria", t / "no6.docx")
    espera_fallo("violeta: lo opcional no va en azul",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "ca.json", [
                      {"parrafo": 4, "tipo": "comentario", "buscar": "habia movido",
                       "categoria": "repeticion", "texto": "Repite 'habia'."}])),
                  "--salida", str(t / "no7.docx")],
                 "sugerencia", t / "no7.docx")
    espera_fallo("violeta: una sugerencia sin motivo",
                 [str(ANOTA), "--fuente", str(fuente),
                  "--marcas", str(marcas(t / "sn.json", [
                      {"parrafo": 2, "tipo": "sugerencia", "buscar": "antes de que aclarara",
                       "categoria": "cacofonia"}])),
                  "--salida", str(t / "no8.docx")],
                 "nota", t / "no8.docx")

    # --tolerante omite SOLO las marcas que fallan; las buenas se pintan.
    tol = t / "tol.docx"
    r = espera_exito("tolerante: genera con las marcas validas",
                     [str(ANOTA), "--fuente", str(fuente), "--tolerante",
                      "--marcas", str(marcas(t / "tol.json", [
                          {"parrafo": 4, "tipo": "correccion", "buscar": "habia dio",
                           "propuesta": "habia dado", "categoria": "verbo"},
                          {"parrafo": 4, "tipo": "correccion", "buscar": "habia dio orden",
                           "propuesta": "habia dado orden", "categoria": "verbo"},
                          {"parrafo": 2, "tipo": "correccion", "buscar": "no existe",
                           "propuesta": "x", "categoria": "tilde"},
                          {"parrafo": 2, "tipo": "comentario", "buscar": "cafe quemao",
                           "categoria": "continuidad", "texto": "Comentario valido."}])),
                      "--salida", str(tol)])
    if r.returncode == 0:
        quedan = [(m["n"], m["buscar"]) for m in
                  json.loads(tol.with_suffix(".resueltas.json").read_text(encoding="utf-8"))["marcas"]]
        if quedan != [(1, "cafe quemao"), (2, "habia dio")]:
            fallos.append(f"tolerante: esperaba conservar 2 marcas numeradas sin huecos y quedan {quedan}")
        elif r.stdout.count("OMITIDA") != 2:
            fallos.append(f"tolerante: no reporta las 2 marcas omitidas\n{r.stdout}")
        else:
            hechas.append("tolerante: omite solo las 2 invalidas y numera sin huecos")

    # Filtro de documento: `7` no es `17`, `cap 1` no es `cap 12`.
    f = t / "filtro" / "Draft"
    f.mkdir(parents=True)
    for nombre in ("07-El-cafetal.txt", "17-El-regreso.txt", "70-Final.txt",
                   "Capitulo 1.txt", "Capitulo 12.txt"):
        (f / nombre).write_text(f"Texto de {nombre}.\n", encoding="utf-8")

    def docs(filtro: str, fuente_dir: Path = t / "filtro", extra: list[str] | None = None) -> list[str]:
        out = t / "f.json"
        r = corre([str(LEER), "--fuente", str(fuente_dir), "--filtro", filtro,
                   "--salida", str(out), *(extra or [])])
        if r.returncode != 0:
            return []
        return [d["nombre"] for d in json.loads(out.read_text(encoding="utf-8"))["meta"]["documentos"]]

    casos = {"7": ["07-El-cafetal"], "07": ["07-El-cafetal"], "17": ["17-El-regreso"],
             "Capitulo 1": ["Capitulo 1"], "capitulo 12": ["Capitulo 12"], "cafetal": ["07-El-cafetal"]}
    malos = {k: (docs(k), v) for k, v in casos.items() if docs(k) != v}
    if malos:
        fallos.append(f"filtro: documentos inesperados (obtenido, esperado) -> {malos}")
    else:
        hechas.append("filtro: numero exacto del binder y bordes numericos")

    # La carpeta de sincronizacion se da una vez en pubia.json y es la fuente
    # estandar: sin --fuente, con su Draft/, y una carpeta Notes en la ruta del
    # usuario no deja fuera el manuscrito.
    base = t / "Notes" / "Novela-sync"
    (base / "Draft").mkdir(parents=True)
    (base / "Draft" / "01-Uno.txt").write_text("Dentro del borrador.\n", encoding="utf-8")
    (base / "suelto.txt").write_text("Fuera del borrador.\n", encoding="utf-8")
    cfg = t / "pubia.json"
    cfg.write_text(json.dumps({"scrivener_sync": str(base), "modo_parrafos": "lineas"}),
                   encoding="utf-8")
    out = t / "cfg.json"
    r = corre([str(LEER), "--config", str(cfg), "--salida", str(out)])
    if r.returncode != 0:
        fallos.append(f"config: la extraccion desde scrivener_sync fallo\n{r.stderr.strip()}")
    else:
        textos = " ".join(p["texto"] for p in json.loads(out.read_text(encoding="utf-8"))["parrafos"])
        if "Dentro del borrador" not in textos or "Fuera del borrador" in textos:
            fallos.append(f"config: Draft/ o Notes/ en la ruta mal resueltos ({textos!r})")
        else:
            hechas.append("config: scrivener_sync como fuente estandar, Draft/ y Notes/ solo dentro")

    # Una carpeta estandar sin Draft/ es una sincronizacion que no se ha hecho:
    # se para en vez de leer lo que haya suelto.
    sin_draft = t / "sin-draft"
    sin_draft.mkdir()
    (sin_draft / "suelto.txt").write_text("Texto suelto.\n", encoding="utf-8")
    cfg2 = t / "pubia2.json"
    cfg2.write_text(json.dumps({"scrivener_sync": str(sin_draft)}), encoding="utf-8")
    espera_fallo("config: scrivener_sync sin Draft/",
                 [str(LEER), "--config", str(cfg2), "--salida", str(t / "nodraft.json")],
                 "Draft/", t / "nodraft.json")

    # La biblia al dia antes de revisar: que falta antes del capitulo, sin
    # contar el propio capitulo, y que ha cambiado desde que se absorbio.
    bib = t / "bib"
    (bib / "Draft").mkdir(parents=True)
    for nombre, texto in (("01-Uno.txt", "Uno dos tres.\n"), ("02-Dos.txt", "Cuatro cinco.\n"),
                          ("03-Tres.txt", "Seis siete ocho.\n")):
        (bib / "Draft" / nombre).write_text(texto, encoding="utf-8")
    man, hue = t / "bib.json", t / "huellas.json"

    def estado(*extra: str) -> subprocess.CompletedProcess:
        corre([str(LEER), "--fuente", str(bib), "--salida", str(man)])
        return corre([str(ESTADO), "--manuscrito", str(man), "--huellas", str(hue), *extra])

    pasos = []
    r = estado("--antes-de", "3")
    pasos.append(("biblia vacia: 2 pendientes antes del 3, el 3 fuera",
                  r.stdout.strip().splitlines()[-1].startswith("ACTUALIZAR: 2 documento(s)")
                  and "03-Tres" not in r.stdout))
    r = estado("--antes-de", "3", "--umbral-palabras", "3")
    pasos.append(("por encima del umbral se pregunta",
                  r.stdout.strip().splitlines()[-1].startswith("PREGUNTAR")))
    estado("--marcar", "1", "2")
    r = estado("--antes-de", "3")
    pasos.append(("tras --marcar esta al dia", r.stdout.strip().splitlines()[-1].startswith("AL DIA")))
    (bib / "Draft" / "02-Dos.txt").write_text("Cuatro cinco, corregido.\n", encoding="utf-8")
    r = estado("--antes-de", "3")
    pasos.append(("un capitulo corregido se detecta como cambiado",
                  "cambiado  02-Dos" in r.stdout and "ACTUALIZAR: 1 documento(s)" in r.stdout))
    estado("--marcar", "3")
    (bib / "Draft" / "03-Tres.txt").unlink()
    r = estado()
    pasos.append(("un capitulo absorbido y borrado se avisa", "AVISO     03-Tres.txt" in r.stdout))
    malos = [n for n, ok in pasos if not ok]
    if malos:
        fallos.append(f"estado de la biblia: {malos}\n{r.stdout}{r.stderr}")
    else:
        hechas.append("estado de la biblia: pendientes antes del capitulo, umbral, marcar, cambios y borrados")

    # Ciclo de decisiones: el autor aplica una correccion y rechaza otra.
    corregido = (t / "sync" / "Draft" / "07-El-cafetal.txt")
    corregido.write_text(CAPITULO.replace("habia dio", "habia dado"), encoding="utf-8")
    nueva = t / "nueva.json"
    espera_exito("re-extraccion tras las correcciones a mano",
                 [str(LEER), "--fuente", str(t / "sync"), "--filtro", "07-", "--salida", str(nueva)])
    if sidecar.exists() and nueva.exists():
        r = espera_exito("lectura de decisiones",
                         [str(DECIDE), "--resueltas", str(sidecar), "--fuente", str(fuente),
                          "--nueva-fuente", str(nueva), "--salida", str(t / "dec.json")])
        if r.returncode == 0:
            datos = json.loads((t / "dec.json").read_text(encoding="utf-8"))["decisiones"]
            dec = {d["n"]: d["decision_inferida"] for d in datos}
            # Numeracion esperada, por posicion en el texto: #1 comentario a
            # todo el parrafo 2, #2 la sugerencia y #3 el comentario del mismo
            # parrafo, #4 el tratamiento del 3, #5 el verbo y #6 la supresion
            # del 4, y #7 la recomendacion naranja del 4. El autor solo aplico
            # el verbo: la sugerencia y la recomendacion que dejo tal cual son
            # "descartadas", no "rechazadas".
            esperado = {1: "sin cambios", 2: "descartada", 3: "sin cambios",
                        4: "rechazada", 5: "aceptada", 6: "rechazada",
                        7: "descartada"}
            discrepan = {n: (dec.get(n), v) for n, v in esperado.items() if dec.get(n) != v}
            if discrepan:
                fallos.append(f"decisiones: deduccion inesperada (obtenido, esperado) -> {discrepan}")
            else:
                hechas.append("deduccion: 1 aceptada, 2 rechazadas, 1 sugerencia y 1 "
                              "recomendacion descartadas y 2 sin cambios, desde el "
                              "manuscrito corregido")
            # La via principal del autor: rellenar la columna Decision en Word.
            # Sin esta prueba, el parseo de la tabla del .docx no lo cubre nada.
            doc_anotado = Document(str(docx))
            tabla = doc_anotado.tables[-1]
            escritas = {"2": "no, es la voz de Marta", "5": "sí", "7": "ok, mejor con punto"}
            for fila in tabla.rows[1:]:
                valor = escritas.get(fila.cells[0].text.strip())
                if valor:
                    fila.cells[-1].text = valor
            anotado = t / "cap-07-v1-anotado.docx"
            doc_anotado.save(str(anotado))
            r = espera_exito("decisiones: columna Decision rellenada en Word",
                             [str(DECIDE), "--resueltas", str(sidecar), "--docx", str(anotado),
                              "--salida", str(t / "dec-docx.json")])
            if r.returncode == 0:
                filas = json.loads((t / "dec-docx.json").read_text(encoding="utf-8"))["decisiones"]
                por_n = {f["n"]: (f["decision_autor"], f["nota_autor"]) for f in filas}
                espera = {2: "rechazada", 5: "aceptada", 7: "aceptada"}
                mal = {n: por_n.get(n) for n, v in espera.items() if por_n.get(n, ("",))[0] != v}
                if mal:
                    fallos.append(f"columna Decision: esperaba {espera} y obtengo {mal}")
                elif por_n[2][1] != "no, es la voz de Marta":
                    fallos.append(f"columna Decision: no conserva las palabras del autor ({por_n[2][1]!r})")
                elif por_n[1][0] != "sin decidir":
                    fallos.append(f"columna Decision: una celda vacia no es una decision ({por_n[1]})")
                else:
                    hechas.append("columna Decision del .docx: si, no con motivo, vacia, "
                                  "y las palabras del autor intactas")

            # Lo dicho en el chat entra en el mismo JSON y manda sobre lo demas.
            r = corre([str(DECIDE), "--resueltas", str(sidecar), "--decision", "4=no, es su voz",
                       "--salida", str(t / "dec-chat.json")])
            fila = next((d for d in json.loads((t / "dec-chat.json").read_text(encoding="utf-8"))
                         ["decisiones"] if d["n"] == 4), {}) if r.returncode == 0 else {}
            if fila.get("decision_autor") != "rechazada" or fila.get("nota_autor") != "no, es su voz":
                fallos.append(f"decisiones: --decision no queda en el JSON ({fila})\n{r.stderr}")
            elif corre([str(DECIDE), "--resueltas", str(sidecar), "--decision", "99=no"]).returncode == 0:
                fallos.append("decisiones: --decision acepta una marca que no existe")
            else:
                hechas.append("decisiones dichas en el chat: entran en el JSON y se validan")

            # Rondas sin limite: la fuente de la revision sale del sidecar, se
            # comprueba su huella y el hilo `previa` llega a decisiones.json.
            r = corre([str(DECIDE), "--resueltas", str(sidecar), "--nueva-fuente", str(nueva),
                       "--salida", str(t / "dec-sin-fuente.json")])
            filas = (json.loads((t / "dec-sin-fuente.json").read_text(encoding="utf-8"))["decisiones"]
                     if r.returncode == 0 else [])
            if {d["n"]: d["decision_inferida"] for d in filas} != dec:
                fallos.append(f"decisiones: sin --fuente no toma la del sidecar\n{r.stderr}")
            elif next((d["previa"] for d in filas if d["n"] == 5), "") != "v0#9":
                fallos.append("decisiones: el hilo 'previa' no llega a decisiones.json")
            else:
                hechas.append("decisiones: fuente de la revision tomada del sidecar e hilo 'previa'")
            pisada = t / "pisada.json"
            pisada.write_text(nueva.read_text(encoding="utf-8"), encoding="utf-8")
            espera_fallo("decisiones contra una fuente regenerada (otra huella)",
                         [str(DECIDE), "--resueltas", str(sidecar), "--fuente", str(pisada),
                          "--nueva-fuente", str(nueva), "--salida", str(t / "dec-pisada.json")],
                         "huella", t / "dec-pisada.json")

    # Replica: pubia rebate una vez un rechazo; despues manda el autor.
    if sidecar.exists():
        rep = {"parrafo": 4, "tipo": "correccion", "buscar": "habia dio", "propuesta": "habia dado",
               "categoria": "verbo", "nota": "Participio.", "previa": "v1#1",
               "replica": "«dio» no es participio: con «habia» va «dado» (RAE, Nueva gramatica 28.5)."}
        espera_fallo("replica sin la marca a la que contesta",
                     [str(ANOTA), "--fuente", str(fuente), "--marcas",
                      str(marcas(t / "rp0.json", [{**rep, "previa": ""}])), "--salida", str(t / "cap-07-v9.docx")],
                     "previa", t / "cap-07-v9.docx")
        r = corre([str(ANOTA), "--fuente", str(fuente), "--marcas", str(marcas(t / "rp.json", [rep])),
                   "--salida", str(t / "cap-07-v2.docx")])
        s2 = t / "cap-07-v2.resueltas.json"
        lado = json.loads(s2.read_text(encoding="utf-8"))["marcas"] if s2.exists() else []
        if r.returncode != 0 or not lado or "Réplica" not in lado[0]["nota"] or not lado[0].get("replica"):
            fallos.append(f"replica: no se pinta o no llega al sidecar\n{r.stderr}")
        else:
            hechas.append("replica: rebate un rechazo con su argumento y queda en el sidecar")
            espera_fallo("replica: una segunda vez sobre la misma marca",
                         [str(ANOTA), "--fuente", str(fuente), "--marcas",
                          str(marcas(t / "rp2.json", [{**rep, "previa": f"v2#{lado[0]['n']}",
                                                       "replica": "Insisto."}])),
                          "--salida", str(t / "cap-07-v3.docx")],
                         "ultima palabra", t / "cap-07-v3.docx")

    # Que parrafos toco el autor entre dos rondas: modificado, nuevo, eliminado.
    if fuente.exists() and nueva.exists():
        r = corre([str(COMPARA), "--antes", str(fuente), "--despues", str(fuente)])
        sin = r.returncode == 0 and r.stdout.strip().splitlines()[-1].startswith("SIN CAMBIOS")
        v3 = json.loads(nueva.read_text(encoding="utf-8"))
        ps = v3["parrafos"]
        # v3: se borra el parrafo 3 (dialogo) y se anade uno nuevo al final.
        ps = [p for p in ps if p["id"] != 3] + [{"id": 0, "documento": "x", "tipo": "narracion",
                                                 "palabras": 3, "texto": "Amanecio sin lluvia."}]
        for k, p in enumerate(ps, start=1):
            p["id"] = k
        v3["parrafos"] = ps
        (t / "v3.json").write_text(json.dumps(v3, ensure_ascii=False), encoding="utf-8")
        r1 = corre([str(COMPARA), "--antes", str(fuente), "--despues", str(nueva),
                    "--salida", str(t / "c2.json")])
        r2 = corre([str(COMPARA), "--antes", str(nueva), "--despues", str(t / "v3.json"),
                    "--salida", str(t / "c3.json")])
        c2 = json.loads((t / "c2.json").read_text(encoding="utf-8")) if r1.returncode == 0 else {}
        c3 = json.loads((t / "c3.json").read_text(encoding="utf-8")) if r2.returncode == 0 else {}
        if not sin:
            fallos.append(f"comparar: dos textos identicos no dan SIN CAMBIOS\n{r.stdout}{r.stderr}")
        # (la v1 incluia tambien 08-La-carta; la re-extraccion, solo el 07)
        elif (c2.get("modificados"), c2.get("nuevos"), c2.get("eliminados")) != ([4], [], [5]):
            fallos.append(f"comparar: la correccion del parrafo 4 no se detecta ({c2})\n{r1.stderr}")
        elif (c3.get("modificados"), c3.get("nuevos"), c3.get("eliminados")) != ([], [4], [3]):
            fallos.append(f"comparar: parrafo nuevo o eliminado mal detectado ({c3})\n{r2.stderr}")
        else:
            hechas.append("comparar versiones: sin cambios, modificado, nuevo y eliminado entre rondas")
        # En la ronda siguiente, las violetas solo en lo tocado (p4) y sus vecinos.
        if c2:
            txt = {p["id"]: p["texto"] for p in json.loads(nueva.read_text(encoding="utf-8"))["parrafos"]}
            lejos = next(i for i in sorted(txt) if abs(i - 4) > 1 and txt[i].split())
            def violeta(pid):
                return {"parrafo": pid, "tipo": "sugerencia", "buscar": txt[pid].split()[0],
                        "propuesta": "X", "categoria": "lexico", "nota": "Mas preciso."}
            base = [str(ANOTA), "--fuente", str(nueva), "--cambios", str(t / "c2.json")]
            espera_fallo("ronda siguiente: violeta nueva en un parrafo sin tocar",
                         base + ["--marcas", str(marcas(t / "vl.json", [violeta(lejos)])),
                                 "--salida", str(t / "vl.docx")], "no ha cambiado", t / "vl.docx")
            r = corre(base + ["--marcas", str(marcas(t / "vt.json", [violeta(4)])), "--salida", str(t / "vt.docx")])
            r2 = corre(base + ["--violeta-todo", "--marcas", str(t / "vl.json"), "--salida", str(t / "vt2.docx")])
            if r.returncode != 0 or r2.returncode != 0:
                fallos.append(f"ronda siguiente: violeta en lo tocado o con --violeta-todo rechazada\n{r.stderr}{r2.stderr}")
            else:
                hechas.append("ronda siguiente: violetas solo en lo tocado, salvo --violeta-todo")

    # Puntuacion y rayas: lo correcto no da candidatos y cada error sembrado si.
    BIEN = ["—No vendrá —dijo—. Nunca lo hace.", "—No vendrá. —Cerró la puerta.",
            "—Ya voy —dijo Marta.", "—¿Vienes? —preguntó Tomás—. Te espero.",
            "—¡Fuera de aquí! —gritó.", "—Pues —dijo—, no sé.",
            "Llegó tarde —como siempre—. Nadie dijo nada.", "Dijo «no». Luego se fue... y volvió.",
            "Sin embargo, nadie se movió. Hola, Marta. Marta vino a las 10:30 con 3,5 kilos.",
            "El Sr. Pérez llegó. ¿Qué hora es?, se preguntó.",
            "Leyó «el cartel decía “cerrado” en rojo» y siguió."]
    MAL = {"- Hola, Marta.": "raya-dialogo", "— Ya voy.": "espacio-tras-raya",
           "—Ya voy—dijo Tomás.": "espacio-antes-inciso",
           "—No vendrá —dijo.— Nunca lo hace.": "signo-antes-de-raya",
           "—Ya voy —dijo—.": "raya-de-cierre-final",
           "—Febriles —Stuart salió de la sala.": "inciso-no-de-habla",
           "¿Vienes? Claro que sí!": "falta-apertura", "Se fue.. y volvió.": "puntos-suspensivos",
           "Sin embargo nadie vino.": "coma-tras-conector", "Dijo «no.» Y se fue.": "punto-antes-de-comillas",
           "Se fue . Volvió.": "espacio-antes-de-signo", "Llegó tarde —como siempre. Calló.": "inciso-sin-cerrar",
           "—Pues, —dijo— no sé.": "coma-antes-de-inciso", "Él miró.luego se fue.": "falta-espacio-despues",
           "—Adiós Marta.": "vocativo-sin-coma", "Dijo “no” y se fue.": "comillas-idioma",
           'Gritó "basta" dos veces.': "comillas-idioma"}
    punt = t / "punt"
    (punt / "Draft").mkdir(parents=True)
    (punt / "Draft" / "01-P.txt").write_text("\n".join(BIEN + list(MAL)) + "\n", encoding="utf-8")
    pf = t / "punt.json"
    corre([str(LEER), "--fuente", str(punt), "--salida", str(pf)])
    r = corre([str(PUNTUA), "--fuente", str(pf), "--salida", str(t / "punt-c.json")])
    if r.returncode != 0:
        fallos.append(f"puntuacion: el comprobador fallo\n{r.stderr}")
    else:
        cands = json.loads((t / "punt-c.json").read_text(encoding="utf-8"))["candidatos"]
        textos = {p["id"]: p["texto"] for p in json.loads(pf.read_text(encoding="utf-8"))["parrafos"]}
        falsos = [(textos[c["parrafo"]], c["regla"]) for c in cands if textos[c["parrafo"]] in BIEN]
        reglas = {}
        for c in cands:
            reglas.setdefault(textos[c["parrafo"]], set()).add(c["regla"])
        perdidos = {k: v for k, v in MAL.items() if v not in reglas.get(k, set())}
        anclan = all(c["buscar"] in textos[c["parrafo"]] for c in cands)
        if falsos:
            fallos.append(f"puntuacion: candidatos sobre frases correctas {falsos}")
        elif perdidos:
            fallos.append(f"puntuacion: errores sembrados que no detecta {perdidos}")
        elif not anclan:
            fallos.append("puntuacion: un candidato trae un 'buscar' que no es literal del parrafo")
        else:
            hechas.append(f"puntuacion y rayas: {len(MAL)} errores detectados, 0 falsos sobre {len(BIEN)} frases correctas")

    # Comillas segun el idioma: en ingles, “” y nada de ¿¡ ni punto fuera de las comillas.
    ing = t / "ing"
    (ing / "Draft").mkdir(parents=True)
    (ing / "Draft" / "01-E.txt").write_text(
        "He said, “Fine.” Are you coming? Yes!\n“She told me ‘never’ again,” he said.\n"
        "She read «closed» on the door.\n", encoding="utf-8")
    ef = t / "ing.json"
    corre([str(LEER), "--fuente", str(ing), "--salida", str(ef)])
    r = corre([str(PUNTUA), "--fuente", str(ef), "--idioma", "en", "--salida", str(t / "ing-c.json")])
    if r.returncode != 0:
        fallos.append(f"comillas: el comprobador fallo en ingles\n{r.stderr}")
    else:
        cands = json.loads((t / "ing-c.json").read_text(encoding="utf-8"))["candidatos"]
        if [(c["regla"], c["buscar"], c.get("propuesta")) for c in cands] != \
                [("comillas-idioma", "«closed»", "“closed”")]:
            fallos.append(f"comillas: en ingles se esperaba solo «closed» -> “closed” y salio {cands}")
        else:
            hechas.append("comillas segun el idioma: latinas en espanol, inglesas en ingles")

    # Estado de las revisiones: sin revisar, abierta, cerrada y cambiada.
    if sidecar.exists():
        rev = t / "rev" / "cap-07"
        rev.mkdir(parents=True)
        v1 = json.loads(fuente.read_text(encoding="utf-8"))
        (rev / "cap-07-v1.fuente.json").write_text(json.dumps(v1, ensure_ascii=False), encoding="utf-8")
        res = json.loads(sidecar.read_text(encoding="utf-8"))
        res["meta"]["fuente"] = str(rev / "cap-07-v1.fuente.json")
        (rev / "cap-07-v1.resueltas.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
        man_rev = t / "man-rev.json"

        def estados() -> dict:
            corre([str(LEER), "--fuente", str(t / "sync"), "--salida", str(man_rev)])
            r = corre([str(ESTREV), "--manuscrito", str(man_rev), "--revisiones", str(t / "rev"),
                       "--salida", str(t / "estrev.json")])
            if r.returncode != 0:
                return {"error": r.stderr}
            return {d["documento"]: d["estado"]
                    for d in json.loads((t / "estrev.json").read_text(encoding="utf-8"))["documentos"]}

        # El 07 ya esta corregido en disco (ciclo de decisiones): su texto cambio.
        e1 = estados()
        (t / "sync" / "Draft" / "07-El-cafetal.txt").write_text(CAPITULO, encoding="utf-8")
        e2 = estados()
        (rev / "cap-07-v1.decisiones.json").write_text(json.dumps({"decisiones": [
            {"tipo": "correccion", "decision_autor": "rechazada", "decision_inferida": ""}]}),
            encoding="utf-8")
        e3 = estados()
        esperado = ({"07-El-cafetal": "CAMBIADO", "08-La-carta": "ABIERTA"},
                    {"07-El-cafetal": "ABIERTA", "08-La-carta": "ABIERTA"},
                    {"07-El-cafetal": "CERRADA", "08-La-carta": "CERRADA"})
        if (e1, e2, e3) != esperado:
            fallos.append(f"estado de revisiones: {(e1, e2, e3)} frente a {esperado}")
        else:
            hechas.append("estado de revisiones: cambiado, abierta y cerrada por documento")

if fallos:
    print("El pipeline tiene problemas:", file=sys.stderr)
    for f in fallos:
        print(f"  - {f}", file=sys.stderr)
    sys.exit(1)
for h in hechas:
    print(f"  ok  {h}")
print(f"Pipeline correcto: {len(hechas)} comprobaciones.")
