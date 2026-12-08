"""Simulação de capacidade com matriz de distâncias viárias assimétrica."""
from pathlib import Path
import json
import math

ROOT = Path(__file__).parent
network = json.loads((ROOT/"rede.json").read_text(encoding="utf8"))
points, meters = network["pontos"], network["metros"]
if not points or len(meters) != len(points) or any(len(row) != len(points) for row in meters):
    raise ValueError("Matriz de distâncias incompatível com os pontos.")
if points[0]["kg"] != 0 or any(not math.isfinite(p["kg"]) or p["kg"] < 0 for p in points):
    raise ValueError("Cargas inválidas; o depósito deve ter carga zero.")
if any(not math.isfinite(v) or v < 0 for row in meters for v in row):
    raise ValueError("Distâncias devem ser finitas e não negativas.")
results = {}
for capacity in (150,250,400):
    if capacity <= 0 or any(p['kg'] > capacity for p in points[1:]):
        raise ValueError(f'Carga individual excede a capacidade de {capacity} kg.')
    for nearest in (False, True):
        waiting = list(range(1,len(points)))
        rows = []
        distance = 0
        trip = 0
        while waiting:
            trip += 1
            location = load = 0
            while True:
                fits = [i for i in waiting if load + points[i]["kg"] <= capacity]
                if not fits:
                    break
                dest = min(fits,key=lambda i:meters[location][i]) if nearest else fits[0]
                waiting.remove(dest)
                leg = meters[location][dest]
                distance += leg
                load += points[dest]["kg"]
                rows.append([trip,points[dest]["nome"],points[dest]["endereco"],points[dest]["kg"],load,round(leg/1000,2)])
                location = dest
            if location == 0:
                raise RuntimeError('Nenhuma coleta possível nesta viagem.')
            leg = meters[location][0]
            distance += leg
            rows.append([trip,"Retorno a Bresser",points[0]["endereco"],0,0,round(leg/1000,2)])
        assert sum(r[3] for r in rows) == sum(p["kg"] for p in points)
        key=f"{capacity} kg · "+("vizinho mais próximo" if nearest else "ordem da lista")
        results[key]={"cards":[["Distância (km)",round(distance/1000,2)],["Viagens",trip],
                              ["Carga coletada (kg)",sum(p["kg"] for p in points)]],"rows":rows}
(ROOT/"docs/dados.json").write_text(json.dumps(results,ensure_ascii=False),encoding="utf8")
