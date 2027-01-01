# Modelo de ameaças: Pedágio Sem Cabine API

['Consulta com placa ou dado pessoal disfarçado de campo extra, recusada por contrato fechado', 'Webhook apontado para rede interna ou endereço codificado, recusado no registro e na entrega', 'Valor inventado para rodovia fora do recorte, que faria alguém pagar errado: resposta nula com aviso', 'Dado velho de valor ou prazo apresentado como atual: frescor com validade e gate que reprova ao vencer', 'Link falso de pagamento citado como canal oficial: a API só orienta digitar o canal da concessionária']

## Ativos e fronteiras

['Regra de prazo, valor e multa com fonte e data', 'Segredo de webhook de quem integra', 'Disponibilidade da consulta para quem integra lembrete']

## Ameaças tratadas

['Entrada fechada com campo extra recusado e erro sem eco', 'SSRF recusado com resolução e redirecionamento conferidos', 'Frescor vencido reprova no gate e na carga dos dados', 'Limite de requisições e teto de corpo com resposta 429 e 413']

## Fora do alcance declarado

['Consulta de placa em base de terceiro e emissão de boleto', 'Pagamento do pedágio e negociação de multa', 'Tarifa por categoria e desconto de usuário frequente fora do recorte']

Canário de detecção (A49, acesso dispara alerta ao mantenedor): https://canarytokens.com/traffic/static/feedback/szylulrjeaclluahke8wjf529/contact.php

## Catálogo de ameaças A57 a A64 e matriz A65 (correção de 31/12/2026)

Superfície conferida neste produto: API FastAPI local, CLI, demo estática e webhook assinado de lembrete. A dor que ele
resolve é passagem em pedágio free flow esquecida até virar multa, sem placa e sem consulta a terceiro; ameaça que não toca essa superfície entra como
N/A por superfície inexistente, nunca por improbabilidade.

| Item | Leitura neste repo | Prevenção e prova |
|---|---|---|
| A57 cobertura por catálogo | entrada hostil, segredo, dependência, CI, dado com fonte e frescor, interface | matriz viva neste arquivo e em docs/MATRIZ-TESTES.md quando presente; lacuna nomeada reprova a entrega |
| A58 ASVS por risco | sem conta, sem sessão e sem dado pessoal persistido no servidor | validação de entrada no núcleo `src/pedagio_sem_cabine_api/core/prazo.py`, erro legível sem eco de dado hostil, CSP fechada na vitrine |
| A59 LLM e agente | sem modelo, sem prompt e sem ferramenta de agente neste produto | N/A por superfície inexistente; texto vindo de fora é dado, nunca instrução executável |
| A60 KEV e inventário | dependências e actions fixadas por SHA | Dependabot, auditoria de dependências e alertas conferidos na auditoria recorrente |
| A61 SLSA e proveniência | release com SBOM quando o workflow de release roda | SBOM no CI e actions por SHA com actions.lock onde presente |
| A62 superfícies | API FastAPI local, CLI, demo estática e webhook assinado de lembrete | trilha própria por superfície nos testes e no gate visual ou de contrato |
| A63 humano | cópia do repo, link falso e uso fora do recorte declarado | canário A49 plantado sem acesso, fonte e validade declaradas, recorte no README |
| A64 resposta exercitada | falha de Pages, dado vencido e regressão de regra | runbook de operação em docs/RUNBOOK.md, drill de rollback e frescor que reprova ao vencer |

Matriz de testes A65: unidade e tabela de decisão no núcleo
`src/pedagio_sem_cabine_api/core/prazo.py` rodadas por `pytest`, fuzz de entrada hostil,
mutação dirigida dos vereditos, cobertura com limiar onde a stack mede,
lint e tipos, contrato de dados e de demo quando há API ou dado
versionado, gate visual com axe, console silencioso e regressão quando
há interface, segredos em histórico, SAST, SBOM e drill de rollback no
CI. Camada sem superfície neste produto fica N/A nomeada na matriz do
repo, com o motivo escrito, e nunca é pulada em silêncio.
