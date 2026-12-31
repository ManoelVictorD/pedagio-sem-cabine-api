# Pedágio Sem Cabine API

API livre que devolve vencimento, dias restantes, valor de referência e multa do pedágio free flow por rodovia, data da passagem e tag, com webhook assinado de lembrete. Sem placa e sem consulta a base de terceiro.

Demo: https://manoelvictord.github.io/pedagio-sem-cabine-api/

## A dor

O free flow no Sistema Anchieta-Imigrantes começou em 01/12/2026 a R$ 20,30 por sentido. Quem não tem tag tem 30 dias para pagar em silêncio, sem boleto na mão, e depois recebe multa de R$ 195,23 e cinco pontos (cobertura de 20/12/2026 com dados das concessionárias). A dor é descobrir o pedágio pela multa. Esta API calcula o prazo para motorista, locadora, frota pequena e aplicativo de viagem integrarem lembrete antes do vencimento.

## O que faz

['Consulta de prazo por rodovia, data da passagem, tag e sentidos, via POST e GET em /v1/prazo', 'Vencimento, dias restantes e situação: dentro do prazo, vence hoje, vencido com multa, cobrado na tag ou pago na cabine', 'Valor de referência só onde a fonte publica: Anchieta-Imigrantes, R$ 20,30 por sentido; outra rodovia devolve null com aviso, nunca zero inventado', 'Lembretes sugeridos 7 dias, 1 dia e no vencimento, e webhook assinado com evento prazo.lembrete', 'Regra, fontes, metodologia e mudanças com frescor declarado e validade de 45 dias', 'Demo local em placa de rodovia com o mesmo núcleo da API, contrato testado', 'CLI com o mesmo núcleo, OpenAPI, cache com ETag, limite de requisições e auditoria só com contagens']

## Como usar

Suba o serviço local e consulte POST /v1/prazo com rodovia, data_passagem, tem_tag e sentidos, ou use a demo publicada e a CLI consultar com as mesmas flags. Para lembrete, assine o webhook prazo.lembrete com segredo próprio e confira a assinatura HMAC de cada entrega.

## Limites honestos

Não consulta placa, não emite boleto e não paga o pedágio por você. Não cobre desconto de usuário frequente nem tarifa por categoria fora do recorte. Pague sempre pelo canal oficial da concessionária, digitado por conta própria.

## Fontes e frescor

Cobertura de 20/12/2026 com dados das concessionárias do Sistema Anchieta-Imigrantes, registrada na análise de mercado de 24/12/2026 e conferida em 31/12/2026. Frescor com validade de 45 dias em data/frescor.json: vencido, o gate de frescor reprova até nova conferência.

## Desenvolvimento

Python 3.12 com FastAPI. Suite pytest com cobertura mínima de 95%, ruff, mypy, mutação dirigida, fuzz do parser, contrato de dados, orçamento de performance e demo estática sem dependência.

## Segurança e privacidade

Sem placa, sem CPF, sem banco e sem dado pessoal persistido. Webhook só para URL pública HTTPS com defesa contra SSRF, segredo nunca devolvido, assinatura HMAC-SHA256, limite de requisições, teto de corpo, cabeçalhos de segurança e auditoria só com contagens. Erro nunca ecoa o payload.

Canário de detecção (A49): https://canarytokens.com/traffic/static/feedback/szylulrjeaclluahke8wjf529/contact.php

Licença MIT. Feito por Manoel Victor Duarte.
