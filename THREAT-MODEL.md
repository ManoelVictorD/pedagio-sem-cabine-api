# Modelo de ameaças: Pedágio Sem Cabine API

['Consulta com placa ou dado pessoal disfarçado de campo extra, recusada por contrato fechado', 'Webhook apontado para rede interna ou endereço codificado, recusado no registro e na entrega', 'Valor inventado para rodovia fora do recorte, que faria alguém pagar errado: resposta nula com aviso', 'Dado velho de valor ou prazo apresentado como atual: frescor com validade e gate que reprova ao vencer', 'Link falso de pagamento citado como canal oficial: a API só orienta digitar o canal da concessionária']

## Ativos e fronteiras

['Regra de prazo, valor e multa com fonte e data', 'Segredo de webhook de quem integra', 'Disponibilidade da consulta para quem integra lembrete']

## Ameaças tratadas

['Entrada fechada com campo extra recusado e erro sem eco', 'SSRF recusado com resolução e redirecionamento conferidos', 'Frescor vencido reprova no gate e na carga dos dados', 'Limite de requisições e teto de corpo com resposta 429 e 413']

## Fora do alcance declarado

['Consulta de placa em base de terceiro e emissão de boleto', 'Pagamento do pedágio e negociação de multa', 'Tarifa por categoria e desconto de usuário frequente fora do recorte']

Canário de detecção (A49, acesso dispara alerta ao mantenedor): https://canarytokens.com/traffic/static/feedback/szylulrjeaclluahke8wjf529/contact.php
