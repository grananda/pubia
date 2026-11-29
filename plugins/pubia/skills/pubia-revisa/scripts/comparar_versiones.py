#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Compara dos versiones de un capitulo: que parrafos ha tocado el autor.

Es el puente entre una revision y la siguiente. No hay numero maximo de
revisiones, y cada ronda revisa el capitulo entero; pero lo que el autor acaba
de reescribir es texto nuevo, y es donde una correccion suele dejar un error
nuevo (una concordancia rota con el resto de la frase, una palabra repetida, una
coma que sobra). Este script dice cuales son esos parrafos, con su id en la
version nueva y el que tenian en la anterior.

Uso, desde la carpeta de la novela:
  uv run comparar_versiones.py \
    --antes   revisiones/cap-12/cap-12-v1.fuente.json \
    --despues revisiones/cap-12/cap-12-v2.fuente.json \
    --salida  revisiones/cap-12/cap-12-v2.cambios.json

Ultima linea: `SIN CAMBIOS` (el texto es identico: probablemente no se ha
sincronizado Scrivener) o `CAMBIOS: ...` con el recuento.
"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
from pathlib import Path


def cargar(ruta: str) -> dict:
    p = Path(ruta).expanduser()
    if not p.exists():
        raise SystemExit(f"ERROR: no existe {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def comparar(antes: list[dict], despues: list[dict]) -> dict:
    """Empareja los parrafos de las dos versiones.

    Devuelve, para cada parrafo de la version nueva, su estado (`igual`,
    `modificado`, `nuevo`) y el id que tenia antes; y aparte los parrafos de la
    version anterior que ya no estan.
    """
    a = [p["texto"] for p in antes]
    b = [p["texto"] for p in despues]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    filas: list[dict] = []
    eliminados: list[dict] = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(j2 - j1):
                filas.append({"id": despues[j1 + k]["id"], "estado": "igual",
                              "antes": antes[i1 + k]["id"]})
            continue
        viejos = list(range(i1, i2))
        nuevos = list(range(j1, j2))
        # Dentro de un bloque reemplazado, cada parrafo nuevo se empareja con
        # el viejo mas parecido que quede libre; si nada se parece, es nuevo.
        libres = set(viejos)
        for j in nuevos:
            mejor, parecido = None, 0.0
            for i in sorted(libres):
                r = difflib.SequenceMatcher(None, a[i], b[j], autojunk=False).ratio()
                if r > parecido:
                    mejor, parecido = i, r
            if mejor is not None and parecido >= 0.5:
                libres.discard(mejor)
                filas.append({"id": despues[j]["id"], "estado": "modificado",
                              "antes": antes[mejor]["id"], "parecido": round(parecido, 2)})
            else:
                filas.append({"id": despues[j]["id"], "estado": "nuevo", "antes": None})
        for i in sorted(libres):
            eliminados.append({"antes": antes[i]["id"], "texto": a[i]})
    filas.sort(key=lambda f: f["id"])
    return {"parrafos": filas, "eliminados": eliminados}


def main() -> int:
    ap = argparse.ArgumentParser(description="Que parrafos cambiaron entre dos versiones de un capitulo.")
    ap.add_argument("--antes", required=True, help="Fuente JSON sobre la que se hizo la revision anterior")
    ap.add_argument("--despues", required=True, help="Fuente JSON recien extraida")
    ap.add_argument("--salida", help="JSON con el emparejamiento parrafo a parrafo")
    args = ap.parse_args()

    antes, despues = cargar(args.antes), cargar(args.despues)
    res = comparar(antes["parrafos"], despues["parrafos"])
    por_estado = {e: [f["id"] for f in res["parrafos"] if f["estado"] == e]
                  for e in ("igual", "modificado", "nuevo")}

    def lista(ids: list) -> str:
        return ", ".join(str(i) for i in ids[:40]) + (" …" if len(ids) > 40 else "")

    for f in res["parrafos"]:
        if f["estado"] == "modificado":
            print(f"  modificado  {f['id']:>4}  (antes {f['antes']}, parecido {f['parecido']})")
        elif f["estado"] == "nuevo":
            print(f"  nuevo       {f['id']:>4}")
    for e in res["eliminados"]:
        print(f"  eliminado   antes {e['antes']}: {' '.join(e['texto'].split())[:70]}")

    if args.salida:
        ruta = Path(args.salida).expanduser()
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps({
            "meta": {"antes": args.antes, "despues": args.despues,
                     "sha256_antes": antes["meta"].get("sha256", ""),
                     "sha256_despues": despues["meta"].get("sha256", "")},
            "modificados": por_estado["modificado"],
            "nuevos": por_estado["nuevo"],
            "eliminados": [e["antes"] for e in res["eliminados"]],
            "parrafos": res["parrafos"],
            "eliminados_texto": res["eliminados"],
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"JSON: {ruta}")

    if not por_estado["modificado"] and not por_estado["nuevo"] and not res["eliminados"]:
        print("SIN CAMBIOS: el texto es identico al de la revision anterior")
        return 0
    print(f"CAMBIOS: {len(por_estado['modificado'])} modificado(s) [{lista(por_estado['modificado'])}]"
          f"  ·  {len(por_estado['nuevo'])} nuevo(s) [{lista(por_estado['nuevo'])}]"
          f"  ·  {len(res['eliminados'])} eliminado(s)"
          f"  ·  {len(por_estado['igual'])} igual(es)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
