# Rotas de coleta em São Paulo

Como a capacidade do veículo e a ordem de coleta afetam a distância percorrida?

[Abrir painel](https://codetrius.github.io/logistica-rotas-de-coleta/)

## Dados e método

Bresser funciona como base simulada. Os dez pontos de coleta são os ecopontos mais próximos no cadastro, selecionados pela distância aproximada entre as coordenadas. A escolha dos locais não afirma que recebam eletrônicos. Cada ponto tem uma carga hipotética fixa, de 25 a 79 kg. Uma visita recolhe a carga inteira.

A matriz OSRM usa rotas de automóvel sobre a rede do OpenStreetMap. Cada elemento contém a distância da rota recomendada em um sentido. Na ordem da lista, o veículo visita o primeiro ponto pendente que cabe na carga. Pela regra de proximidade, ele escolhe o ponto viável com menor distância viária a partir da parada atual. Volta à base quando nenhum ponto cabe ou todos foram atendidos. As duas regras incluem a volta e partem da mesma matriz. Não há trânsito em tempo real nem restrições específicas de caminhões.

**Resultado.** Para 525 kg e veículo de 250 kg, ambas as regras exigiram três viagens. A lista somou 56,44 km e a proximidade, 41,82 km. Com capacidade de 150 kg, a ordem da lista ficou mais curta: 52,93 km contra 57,57 km. A heurística de proximidade não garante o menor percurso possível.

## Reprodução

~~~sh
python preparar.py
# Opcional: atualizar coordenadas e distâncias antes de recalcular
python obter_rede.py
python preparar.py
python -m http.server 8000 --directory docs
~~~

Abra http://localhost:8000 no navegador.

## Fontes

[Prefeitura de São Paulo, GeoSampa](https://geosampa.prefeitura.sp.gov.br/) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [OSRM, matriz de rotas](https://project-osrm.org/docs/v5.24.0/api/#table-service). O arquivo rede.json preserva os endereços e a matriz usados neste estudo.
