"""Extrai onze ecopontos e obtém distâncias dirigidas na rede de ruas."""
import json
from pathlib import Path
from urllib.request import urlopen
from math import cos, radians

ROOT = Path(__file__).resolve().parent
WFS = ("https://wfs.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wfs?service=WFS&"
       "version=1.0.0&request=GetFeature&typeName=geoportal:ecoponto&srsName=EPSG:4326&outputFormat=application/json")
features = json.load(urlopen(WFS, timeout=60))["features"]
base = next(f for f in features if f["properties"]["nm_ecoponto"] == "Bresser")
lon, lat = base["geometry"]["coordinates"]
def proximity(feature):
    x, y = feature["geometry"]["coordinates"]
    return ((x-lon) * cos(radians(lat)))**2 + (y-lat)**2
chosen = [base] + sorted((f for f in features if f["id"] != base["id"]), key=proximity)[:10]
coords = ";".join(",".join(map(str, f["geometry"]["coordinates"])) for f in chosen)
url = "https://routing.openstreetmap.de/routed-car/table/v1/driving/" + coords + "?annotations=distance"
matrix = json.load(urlopen(url, timeout=60))
assert matrix["code"] == "Ok" and all(all(v is not None for v in row) for row in matrix["distances"])
stops = [{"nome": f["properties"]["nm_ecoponto"], "endereco": f["properties"]["nm_endereco"],
          "coordenadas": f["geometry"]["coordinates"], "kg": 0 if i == 0 else 25 + (i*17)%55}
         for i, f in enumerate(chosen)]
(ROOT/"rede.json").write_text(json.dumps({"pontos": stops, "metros": matrix["distances"]}, ensure_ascii=False, indent=2),encoding="utf8")
