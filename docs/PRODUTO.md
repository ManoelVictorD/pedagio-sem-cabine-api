# Produto: Pedágio Sem Cabine API

## Dor e quem paga

O free flow no Sistema Anchieta-Imigrantes começou em 01/12/2026 a R$ 20,30 por sentido. Quem não tem tag tem 30 dias para pagar em silêncio, sem boleto na mão, e depois recebe multa de R$ 195,23 e cinco pontos (cobertura de 20/12/2026 com dados das concessionárias). A dor é descobrir o pedágio pela multa. Esta API calcula o prazo para motorista, locadora, frota pequena e aplicativo de viagem integrarem lembrete antes do vencimento.

## Entrega

['Consulta de prazo por rodovia, data da passagem, tag e sentidos, via POST e GET em /v1/prazo', 'Vencimento, dias restantes e situação: dentro do prazo, vence hoje, vencido com multa, cobrado na tag ou pago na cabine', 'Valor de referência só onde a fonte publica: Anchieta-Imigrantes, R$ 20,30 por sentido; outra rodovia devolve null com aviso, nunca zero inventado', 'Lembretes sugeridos 7 dias, 1 dia e no vencimento, e webhook assinado com evento prazo.lembrete', 'Regra, fontes, metodologia e mudanças com frescor declarado e validade de 45 dias', 'Demo local em placa de rodovia com o mesmo núcleo da API, contrato testado', 'CLI com o mesmo núcleo, OpenAPI, cache com ETag, limite de requisições e auditoria só com contagens']

## Critérios de aceite

['Passagem sem tag em 26/12/2026 vence em 25/01/2027 com lembretes', 'Com tag e com cabine não há vencimento silencioso', 'Outra rodovia free flow devolve valor null com aviso', 'Demo e API devolvem o mesmo resultado nos casos do contrato', 'Frescor vencido reprova alto']

## Limites honestos

Não consulta placa, não emite boleto e não paga o pedágio por você. Não cobre desconto de usuário frequente nem tarifa por categoria fora do recorte. Pague sempre pelo canal oficial da concessionária, digitado por conta própria.
