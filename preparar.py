"""Simulação de capacidade com matriz de distâncias viárias assimétrica."""
from pathlib import Path
import json

ROOT = Path(__file__).parent
network = json.loads((ROOT/"rede.json").read_text(encoding="utf8"))
points, meters = network["pontos"], network["metros"]
results = {}
for capacity in (150,250,400):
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
            assert location != 0
            leg = meters[location][0]
            distance += leg
            rows.append([trip,"Retorno a Bresser",points[0]["endereco"],0,0,round(leg/1000,2)])
        assert sum(r[3] for r in rows) == sum(p["kg"] for p in points)
        key=f"{capacity} kg · "+("vizinho mais próximo" if nearest else "ordem da lista")
        results[key]={"cards":[["Distância (km)",round(distance/1000,2)],["Viagens",trip],
                              ["Carga coletada (kg)",sum(p["kg"] for p in points)]],"rows":rows}
(ROOT/"docs/dados.json").write_text(json.dumps(results,ensure_ascii=False),encoding="utf8")
