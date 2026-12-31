# Dicionário de dados: Pedágio Sem Cabine API

[['rodovia', 'anchieta-imigrantes, outra-free-flow ou cabine-tradicional'], ['data_passagem', 'Data ISO da passagem pelo pórtico ou cabine'], ['tem_tag', 'Se o veículo tem tag ativa'], ['sentidos', 'Sentidos cobrados, de 1 a 4'], ['vencimento', 'Data da passagem mais 30 dias, ou null com tag e cabine'], ['dias_restantes', 'Dias até o vencimento na data de referência, negativo se vencido'], ['situacao', 'dentro-do-prazo, vence-hoje, vencido-multa, cobrado-na-tag ou pago-na-cabine'], ['valor_referencia_centavos', 'Valor de referência em centavos onde a fonte publica, senão null'], ['multa_centavos', 'Multa depois do prazo em centavos, 19523 na fonte'], ['lembretes_sugeridos', 'Datas de lembrete 7 dias, 1 dia e no vencimento']]

## Fontes e frescor

Cobertura de 20/12/2026 com dados das concessionárias do Sistema Anchieta-Imigrantes, registrada na análise de mercado de 24/12/2026 e conferida em 31/12/2026. Frescor com validade de 45 dias em data/frescor.json: vencido, o gate de frescor reprova até nova conferência.
