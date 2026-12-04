"""Actualiza los CSV incrustados en Power Query. Ejecutar con el proyecto cerrado."""
import base64
import csv
import gzip
import json
import os
from pathlib import Path

SOURCES = {
    "Electoral": "electoral.csv",
    "Capacitación": "capacitacion.csv",
    "Combustible": "combustible.csv",
    "Cartera": "cartera.csv",
    "Auditoría": "auditoria.csv",
}

def main():
    here = Path(__file__).resolve().parent
    model_path = here / "Portafolio.SemanticModel" / "model.bim"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    for table in model["model"]["tables"]:
        name = table["name"]
        data_path = here.parent / "data" / SOURCES[name]
        with data_path.open(encoding="utf-8-sig", newline="") as source:
            header = next(csv.reader(source))
        required = {col["sourceColumn"] for col in table["columns"]}
        if missing := required - set(header):
            raise ValueError(f"Faltan campos en {data_path.name}: {sorted(missing)}")
        zipped = gzip.compress(data_path.read_bytes(), mtime=0)
        encoded = base64.b64encode(zipped).decode("ascii")
        chunks = [encoded[i:i+12000] for i in range(0, len(encoded), 12000)]
        expression = table["partitions"][0]["source"]["expression"]
        start = expression.index("    Bloques = {") + 1
        end = expression.index("    },", start)
        expression[start:end] = [
            '        "' + chunk + ('",' if i + 1 < len(chunks) else '"')
            for i, chunk in enumerate(chunks)
        ]
    temp = model_path.with_suffix(".bim.tmp")
    temp.write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, model_path)
    print("Modelo actualizado. Abre Portafolio.pbip y elige Inicio > Actualizar.")

if __name__ == "__main__":
    main()
