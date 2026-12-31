# Design: Pedágio Sem Cabine API

## Identidade própria

Placa de rodovia sobre asfalto: verde de sinalização #14532d, faixa amarela #f2c230, asfalto #20242a, papel #f7f5ee, título em Arial Narrow caixa alta e números em mono. Objeto central é a placa de prazo com linha do tempo passagem, 30 dias, vencimento e multa. Diferente da ficha fiscal pautada do modelo em estrutura, paleta e tipografia.

## Referências e decisões

Placa de sinalização rodoviária, faixa amarela de asfalto e carimbo de vencimento. Adotado: placa com linha do tempo do prazo e ficha de passagem ao lado. Adaptado: lembretes sugeridos como saída de primeira classe. Rejeitado: ficha fiscal, pauta de papel e qualquer tabela tributária do modelo.

## Estados e responsivo

Carregando com aria-busy até o primeiro cálculo, vazio honesto em outra rodovia com valor não publicado e próxima ação, erro com alerta preservando o digitado e recuperação pelos exemplos prontos.

## Arsenal aplicado (referência, decisão, evidência)

- go-chi/chi e apache/apisix (varredura de 31/12/2026, fila A108): API pequena, roteamento auditável e limite na borda. Decisão: superfície mínima com middleware único de limite, teto de corpo e cabeçalhos. Evidência: `src/pedagio_sem_cabine_api/app.py` e suíte adversária em `tests/test_adversario_api.py`.
- thanos-io/thanos (fila A108): observabilidade sem dado pessoal. Decisão: auditoria só com contagens por rota e status. Evidência: rota `/v1/auditoria/resumo` e teste correspondente.
