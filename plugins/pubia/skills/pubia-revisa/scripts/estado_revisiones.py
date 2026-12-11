#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Que capitulos estan revisados, cuales no y cuales han cambiado desde su ronda.

Un capitulo nunca se da por limpio de memoria. Este script cruza el manuscrito
con revisiones/ y dice, documento a documento:

  SIN REVISAR   ninguna revision lo cubre
  CAMBIADO      su texto ya no es el de su ultima ronda: toca otra
  ABIERTA       la ultima ronda no tiene decisiones.json: el autor no la ha cerrado
  PENDIENTE     cerrada, pero quedan rojos sin aceptar ni rechazar
  CERRADA       cerrada y sin rojos pendientes (limpio en esa ronda)

Uso, desde la carpeta de la novela:
  uv run leer_manuscrito.py --config pubia.json --salida biblia/.cache/manuscrito.json
  uv run estado_revisiones.py --manuscrito biblia/.cache/manuscrito.json --revisiones revisiones
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RE_VERSION = re.compile(r"^(?P<id>.+)-v(?P<n>\d+)\.resueltas\.json$")
ROJO = {"correccion", "supresion"}
RESUELTA = {"aceptada", "rechazada", "reescrita"}


def cargar(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def rondas(revisiones: Path) -> list[dict]:
    """Ultima ronda de cada carpeta de revisiones/, con los documentos que cubre."""
    salida = []
    for carpeta in sorted(p for p in revisiones.iterdir() if p.is_dir()):
        versiones = []
        for f in carpeta.glob("*-v*.resueltas.json"):
            m = RE_VERSION.match(f.name)
            if m:
                versiones.append((int(m.group("n")), m.group("id"), f))
        if not versiones:
            continue
        n, rid, sidecar = max(versiones)
        resueltas = cargar(sidecar) or {}
        meta = resueltas.get("meta", {})
        fuente = None
        for candidata in (carpeta / f"{rid}-v{n}.fuente.json", Path(meta.get("fuente", "")).expanduser()):
            if candidata.name and candidata.exists():
                fuente = cargar(candidata)
                if fuente and meta.get("sha256_fuente") and \
                        fuente.get("meta", {}).get("sha256") != meta["sha256_fuente"]:
                    fuente = None  # regenerada: no es el texto de esa ronda
                if fuente:
                    break
        decisiones = cargar(carpeta / f"{rid}-v{n}.decisiones.json")
        marcas = resueltas.get("marcas", [])
        pendientes = None
        if decisiones:
            pendientes = sum(
                1 for d in decisiones.get("decisiones", [])
                if d.get("tipo") in ROJO
                and d.get("decision_autor") not in RESUELTA
                and d.get("decision_inferida") not in RESUELTA
            )
        salida.append({
            "carpeta": carpeta.name, "id": rid, "version": n,
            "documentos": {d["nombre"]: d.get("sha256") for d in (fuente or {}).get("meta", {}).get("documentos", [])},
            "fuente_conocida": fuente is not None,
            "cerrada": decisiones is not None,
            "rojo": sum(1 for m in marcas if m.get("tipo") in ROJO),
            "azul": sum(1 for m in marcas if m.get("tipo") == "comentario"),
            "naranja": sum(1 for m in marcas if m.get("tipo") == "recomendacion"),
            "violeta": sum(1 for m in marcas if m.get("tipo") == "sugerencia"),
            "rojo_pendiente": pendientes,
        })
    return salida


def main() -> int:
    ap = argparse.ArgumentParser(description="Estado de las revisiones de cada capitulo.")
    ap.add_argument("--manuscrito", required=True, help="JSON de leer_manuscrito.py de toda la novela")
    ap.add_argument("--revisiones", default="revisiones", help="Carpeta revisiones/ de la novela")
    ap.add_argument("--salida", help="JSON con el estado")
    args = ap.parse_args()

    manuscrito = cargar(Path(args.manuscrito).expanduser())
    if not manuscrito:
        print(f"ERROR: no puedo leer {args.manuscrito}", file=sys.stderr)
        return 2
    revisiones = Path(args.revisiones).expanduser()
    lista = rondas(revisiones) if revisiones.is_dir() else []

    filas = []
    for doc in manuscrito["meta"]["documentos"]:
        nombre = doc["nombre"]
        ronda = next((r for r in sorted(lista, key=lambda r: -r["version"])
                      if nombre in r["documentos"]), None)
        if ronda is None:
            # Revision sin fuente legible: se reconoce por el nombre de la carpeta.
            ronda = next((r for r in lista if not r["fuente_conocida"]
                          and r["carpeta"].lower() in nombre.lower()), None)
        if ronda is None:
            estado, detalle = "SIN REVISAR", ""
        else:
            etiqueta = f"{ronda['carpeta']}/v{ronda['version']}"
            sha = ronda["documentos"].get(nombre)
            if ronda["fuente_conocida"] and sha and sha != doc.get("sha256"):
                estado = "CAMBIADO"
            elif not ronda["cerrada"]:
                estado = "ABIERTA"
            elif ronda["rojo_pendiente"]:
                estado = "PENDIENTE"
            else:
                estado = "CERRADA"
            detalle = (f"{etiqueta}  rojo {ronda['rojo']} · azul {ronda['azul']}"
                       + f" · naranja {ronda['naranja']} · violeta {ronda['violeta']}"
                       + (f"  · {ronda['rojo_pendiente']} rojo(s) sin resolver" if ronda["rojo_pendiente"] else "")
                       + ("" if ronda["fuente_conocida"] else "  · huella de la ronda desconocida"))
        filas.append({"documento": nombre, "palabras": doc.get("palabras", 0), "estado": estado,
                      "ronda": None if ronda is None else f"{ronda['carpeta']}/v{ronda['version']}",
                      "detalle": detalle})
        print(f"  {estado:<12} {nombre:<36} {detalle}")

    if args.salida:
        ruta = Path(args.salida).expanduser()
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps({"documentos": filas}, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    cuenta = {e: sum(1 for f in filas if f["estado"] == e)
              for e in ("SIN REVISAR", "CAMBIADO", "ABIERTA", "PENDIENTE", "CERRADA")}
    print("ESTADO: " + "  ·  ".join(f"{k.lower()} {v}" for k, v in cuenta.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
