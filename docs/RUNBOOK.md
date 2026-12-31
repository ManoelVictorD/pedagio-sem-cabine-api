# Operação da pedagio-sem-cabine-api

API local que responde, para rodovia, data da passagem e tag de
passagem, qual free flow e qual prazo entram na passagem, com vigência e fonte da
norma. O erro que importa aqui é destacar valor de referência de outro mês: em
janeiro de 2027 a regra geral muda e quem segue no percentual do teste
emite NF-e errada.

## Subida do serviço

Suba com `pedagio-sem-cabine-api servir` ou, em contêiner,
`docker compose up --build`. A configuração de ambiente está descrita
em `.env.example` e a regra vigente mora em `data/regra-pedagio-ibs.json`.
Antes de publicar regra nova, rode a verificação completa do repo e
confirme a resposta do exemplo central do README, a venda de janeiro
de 2027 em Lucro Presumido.

## Saúde e frescor da norma

O sinal básico é `GET /health` respondendo; o sinal que realmente
protege é o frescor de `data/frescor.json` dentro da validade. Frescor
vencido no CI manda reconferir a norma da free flow e do prazo nas fontes
citadas em `data/regra-pedagio-ibs.json`, atualizar dado e data de
conferência e só então publicar. Esticar validade sem reler a fonte é
proibido neste repo, porque valor de referência velha com data nova é o defeito.

## Diagnóstico: valor de referência errada e webhook mudo

Valor de referência contestada se reproduz com o caso completo da issue, rodovia,
passagem, passagem e data, virando teste que falha antes da correção;
a correção entra citando a fonte da norma. Webhook que não entrega:
confira se a URL do receptor é https pública na porta 443, se ele
valida o HMAC sobre o corpo bruto e se o serviço reiniciou, pois as
assinaturas vivem em memória e somem no restart.

## Rollback da regra

Não há banco nem migração: voltar é publicar a tag anterior, e a regra
volta junto porque está versionada em `data/regra-pedagio-ibs.json`. O
drill de `scripts/drill_rollback.py` exercita esse retorno a cada
push, publicando o artefato, injetando versão defeituosa, detectando
pelo `GET /health` e medindo o RTO. Depois do retorno, confira a saúde,
rode a verificação completa e anote causa e correção no CHANGELOG
antes de republicar a valor de referência com a fonte reconferida.

## Postmortem e escalação

Incidente relevante fechado vira registro escrito neste repositório,
com impacto, linha do tempo, causas contribuintes e ações preventivas
com dono e prazo, revisado antes de fechar e ligado ao commit da
correção. A referência é o capítulo 15 do Google SRE Book, Postmortem
Culture, critério inserido no catálogo em 2026-12-31: sem apontar
pessoa como causa, porque quem falhou foi o sistema. Erro de valor de referência
vai para issue com o caso inteiro; falha de segurança segue o canal
privado do SECURITY.md. O mantenedor é o dono do repositório.
