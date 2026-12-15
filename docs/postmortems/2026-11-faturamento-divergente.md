# Postmortem · faturamento de outubro divergente na reunião

Formato sem culpados: o foco é o sistema que permitiu o erro, e não a pessoa.

## O que aconteceu

Na reunião de resultados, o relatório mostrou R$ 333.739,80 de faturamento em outubro. O financeiro tinha fechado R$ 315.488,80. O pipeline rodou sem erro, e ninguém soube explicar a diferença na hora.

## Linha do tempo

- Na reunião: a diferença de R$ 18.251,00 apareceu no relatório da diretoria.
- Investigação: os arquivos e o banco estavam inteiros. 135 pedidos com o status "estornado", que começou a chegar em 20/10, estavam somados no faturamento.
- Negócio: confirmou que estorno é válido e não entra no faturamento.
- Correção: a regra passou a tirar os estornados, com testes, e o número voltou a bater com o financeiro.

## Causa raiz

A origem passou a enviar pedidos com um status novo, "estornado". A regra do faturamento só tirava os cancelados, e não havia nenhum teste para avisar. A regra existia só no código, na cabeça de uma pessoa.

## O que funcionou

A investigação seguiu uma ordem (o número, os arquivos, o banco, a regra e os testes) e achou a causa sem mexer em nada antes de entender o erro.

## Ações

- [x] Tirar "estornado" do faturamento, no dbt e no Python (Aula 2)
- [x] Teste no dbt `valor_total_ignora_estornados` e no pytest `test_remove_pedidos_estornados` (Aula 2)
- [x] `accepted_values` no staging barra qualquer status desconhecido (Aula 2)
- [x] Pipeline testa a cada push e só publica se passar (Aula 3)
- [x] Padrão do código conferido pela máquina (Aula 4)
- [x] Regra do faturamento documentada e runbook do incidente (Aula 5)
- [ ] Combinar com o time da origem um aviso antes de qualquer status novo
