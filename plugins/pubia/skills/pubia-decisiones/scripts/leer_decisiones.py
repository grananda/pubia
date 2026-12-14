#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["python-docx>=1.2.0"]
# ///
"""Cierra el ciclo de una revision: que acepto y que rechazo el autor.

Tres fuentes de verdad, combinables (la palabra del autor manda sobre la deduccion):

1. Lo que el autor dice en el chat (--decision N=VALOR), que manda sobre lo demas.
2. La columna "Decision" de la tabla resumen del .docx, si el autor la ha
   rellenado en Word (--docx).
3. El manuscrito despues de las correcciones manuales (--nueva-fuente): se
   comprueba, marca a marca, si el texto original sigue ahi o si la propuesta
   aparece ya en el texto. Es la via automatica y no requiere que el autor
   anote nada. El texto de partida es el de esa ronda (<id>-vN.fuente.json), que
   el sidecar apunta con su huella.

Las recomendaciones (naranja) y las sugerencias (violeta) son opcionales: si
siguen igual se dan por "descartadas", que no es un rechazo ni genera regla
salvo que el autor lo pida.

Salida: una tabla por consola y, con --salida, un JSON para que la skill
actualice biblia/decisiones.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ACEPTA = {"si", "sí", "ok", "acepto", "aceptada", "aceptado", "aplicada", "aplicado", "x", "v", "✓", "sip"}
RECHAZA = {"no", "rechazo", "rechazada", "rechazado", "nope", "n"}


def leer_tabla_docx(ruta: Path) -> dict[int, str]:
    from docx import Document

    doc = Document(str(ruta))
    if not doc.tables:
        return {}
    tabla = doc.tables[-1]
    cabecera = [c.text.strip().lower() for c in tabla.rows[0].cells]
    if not cabecera or not cabecera[0].startswith("#"):
        return {}
    try:
        col = next(i for i, c in enumerate(cabecera) if c.startswith("decis"))
    except StopIteration:
        return {}
    decisiones: dict[int, str] = {}
    for fila in tabla.rows[1:]:
        celdas = fila.cells
        try:
            n = int(celdas[0].text.strip())
        except (ValueError, IndexError):
            continue
        valor = celdas[col].text.strip() if col < len(celdas) else ""
        if valor:
            decisiones[n] = valor
    return decisiones


def normaliza_decision(valor: str) -> str:
    bruto = " ".join(valor.split()).strip().lower().rstrip(".")
    if bruto in ACEPTA:
        return "aceptada"
    if bruto in RECHAZA:
        return "rechazada"
    if not bruto:
        return "sin decidir"
    # El autor rara vez escribe solo "no": lo normal es "no, porque...".
    primera = bruto.replace(",", " ").replace(":", " ").split()[0]
    if primera in RECHAZA:
        return "rechazada"
    if primera in ACEPTA:
        return "aceptada"
    return "comentada"


def texto_completo(fuente: dict) -> str:
    return "\n".join(p["texto"] for p in fuente["parrafos"])


def inferir(marca: dict, antes: str, despues: str) -> tuple[str, str]:
    """Deduce que paso con una marca comparando el texto antes y despues."""
    buscar = marca.get("buscar") or ""
    propuesta = (marca.get("propuesta") or "").strip()
    tipo = marca.get("tipo")

    if not buscar:
        return "sin rastro", "comentario a todo el parrafo: no se puede deducir"

    sigue = buscar in despues
    # Una recomendacion y una sugerencia son opcionales: dejarlas tal cual es
    # "descartada", no un rechazo que haya que convertir en regla (salvo que el
    # autor lo diga). La naranja pesa mas que la violeta al leer el informe,
    # pero ninguna de las dos obliga, asi que se deducen igual.
    if tipo in ("sugerencia", "recomendacion"):
        if propuesta and not sigue and propuesta in despues:
            return "aceptada", "el fragmento ya no esta y la propuesta si"
        if not sigue:
            return "atendida", "el fragmento ha cambiado"
        return "descartada", "el fragmento sigue igual: el autor no la tomo"
    if tipo == "correccion":
        if not sigue and propuesta and propuesta in despues:
            return "aceptada", "el original ya no esta y la propuesta si"
        if not sigue:
            return "reescrita", "el original ya no esta, pero tampoco la propuesta literal"
        return "rechazada", "el original sigue en el manuscrito"
    if tipo == "supresion":
        return ("aceptada", "el fragmento ya no esta") if not sigue else ("rechazada", "el fragmento sigue")
    # comentario
    if sigue:
        return "sin cambios", "el pasaje comentado sigue igual"
    return "atendida", "el pasaje comentado ha cambiado"


def main() -> int:
    ap = argparse.ArgumentParser(description="Lee las decisiones del autor sobre una revision.")
    ap.add_argument("--resueltas", required=True,
                    help="JSON *.resueltas.json que genero anota_docx.py junto al .docx")
    ap.add_argument("--docx", help=".docx de la revision, si el autor relleno la columna Decision")
    ap.add_argument("--fuente", help="JSON de fuente con el que se genero la revision "
                                     "(por defecto, el que apunta el sidecar; se comprueba su huella)")
    ap.add_argument("--nueva-fuente", help="JSON de fuente re-extraido tras las correcciones manuales")
    ap.add_argument("--decision", action="append", default=[], metavar="N=VALOR",
                    help="Decision dicha por el autor en el chat, p. ej. '3=no, es la voz de Marta'. "
                         "Repetible. Manda sobre la columna del .docx: es la palabra del autor mas reciente")
    ap.add_argument("--salida", help="Ruta de un JSON con el resultado")
    args = ap.parse_args()

    marcas_json = json.loads(Path(args.resueltas).read_text(encoding="utf-8"))
    marcas = marcas_json.get("marcas", [])
    if not marcas or "n" not in marcas[0]:
        print("ERROR: --resueltas debe apuntar al *.resueltas.json generado junto al .docx "
              "(lleva la numeracion #n que ve el autor).", file=sys.stderr)
        return 2

    anotadas = leer_tabla_docx(Path(args.docx)) if args.docx else {}
    for bruta in args.decision:
        n, sep, valor = bruta.partition("=")
        if not sep or not n.strip().isdigit() or not valor.strip():
            print(f"ERROR: --decision espera N=VALOR (p. ej. 3=no) y recibio {bruta!r}", file=sys.stderr)
            return 2
        anotadas[int(n)] = valor.strip()
    if args.decision:
        conocidas = {m["n"] for m in marcas}
        sobran = sorted(n for n in anotadas if n not in conocidas)
        if sobran:
            print(f"ERROR: --decision sobre marcas que no existen en esta revision: {sobran}", file=sys.stderr)
            return 2

    antes = despues = ""
    if args.nueva_fuente:
        # La fuente de la revision es la que anota_docx dejo apuntada en el
        # sidecar: asi no hay que adivinarla, por muchas rondas que haya.
        meta = marcas_json.get("meta", {})
        ruta_fuente = args.fuente or meta.get("fuente")
        if not ruta_fuente or not Path(ruta_fuente).expanduser().exists():
            print("ERROR: no encuentro la fuente sobre la que se hizo esta revision "
                  f"({ruta_fuente or 'el sidecar no la apunta'}); pasala con --fuente.", file=sys.stderr)
            return 2
        fuente_rev = json.loads(Path(ruta_fuente).expanduser().read_text(encoding="utf-8"))
        # Deducir contra otro texto daria decisiones falsas sin avisar.
        esperada = meta.get("sha256_fuente")
        if esperada and fuente_rev.get("meta", {}).get("sha256") != esperada:
            print(f"ERROR: {ruta_fuente} no es el texto sobre el que se hizo esta revision (la huella "
                  "no coincide: se ha regenerado). Pasa con --fuente la fuente de esa version "
                  "(<id>-vN.fuente.json), o decide sin --nueva-fuente.", file=sys.stderr)
            return 2
        antes = texto_completo(fuente_rev)
        despues = texto_completo(json.loads(Path(args.nueva_fuente).read_text(encoding="utf-8")))

    filas = []
    for marca in sorted(marcas, key=lambda m: m["n"]):
        decision = normaliza_decision(anotadas.get(marca["n"], ""))
        nota_autor = anotadas.get(marca["n"], "")
        inferida, motivo = ("", "")
        if despues:
            inferida, motivo = inferir(marca, antes, despues)
        filas.append({
            "n": marca["n"],
            "parrafo": marca.get("parrafo"),
            "tipo": marca.get("tipo"),
            "categoria": marca.get("categoria"),
            "buscar": marca.get("buscar", ""),
            "propuesta": marca.get("propuesta", ""),
            # Una sugerencia lleva su motivo en "nota", no en "texto".
            "comentario": marca.get("texto") or marca.get("nota", ""),
            # Si la marca repite una de una ronda anterior, cual (p. ej. "v1#7").
            "previa": marca.get("previa", ""),
            # Si pubia rebatio aqui un rechazo anterior: lo que el autor decida ahora es definitivo.
            "replica": marca.get("replica", ""),
            "decision_autor": decision,
            "nota_autor": nota_autor,
            "decision_inferida": inferida,
            "motivo": motivo,
        })

    ancho = 58
    print(f"{'#':>3}  {'tipo':<11} {'categoria':<13} {'autor':<12} {'inferida':<12} texto")
    print("-" * 110)
    for f in filas:
        muestra = " ".join((f["buscar"] or f["comentario"]).split())[:ancho]
        print(f"{f['n']:>3}  {f['tipo']:<11} {f['categoria']:<13} "
              f"{f['decision_autor']:<12} {f['decision_inferida']:<12} {muestra}")

    rechazadas = [f for f in filas if f["decision_autor"] == "rechazada" or f["decision_inferida"] == "rechazada"]
    print("-" * 110)
    print(f"total {len(filas)}  ·  rechazadas {len(rechazadas)}  ·  "
          f"aceptadas {sum(1 for f in filas if 'aceptada' in (f['decision_autor'], f['decision_inferida']))}  ·  "
          f"descartadas {sum(1 for f in filas if f['decision_inferida'] == 'descartada')}")
    definitivas = [f for f in filas if f["replica"] and "aceptada" not in (f["decision_autor"], f["decision_inferida"])]
    if definitivas:
        print(f"replicas no aceptadas {len(definitivas)} [{', '.join(str(f['n']) for f in definitivas)}]: "
              "la ultima palabra es del autor; van a decisiones.md como regla y no vuelven")
    if not anotadas and not despues:
        print("AVISO: sin --docx anotado, --decision ni --nueva-fuente no hay nada que deducir; "
              "pasa al menos uno.")

    if args.salida:
        ruta = Path(args.salida).expanduser()
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps({"meta": marcas_json.get("meta", {}), "decisiones": filas},
                                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"JSON: {ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
