# dataops-curso-historia

Projeto prático do curso **Engenharia de Dados: DataOps, CI/CD e Liderança Técnica** (Alura), com Bruno Corrêa.

Ao longo das aulas, um pipeline de dados de uma loja (pedidos, clientes e produtos) sai do nível 1 de maturidade, com scripts que funcionam mas sem testes nem automação, e chega a um projeto com testes, CI/CD, padrões de código e métricas.

## O caso

Na reunião de resultados, o relatório mostrou um faturamento de outubro diferente do que o financeiro fechou, e ninguém soube explicar de onde veio o número. Você é o engenheiro de dados da loja: ao longo das aulas, vai investigar o erro, corrigir e garantir que ele não volte.

## Comandos da Aula 6 · Medindo a transformação DataOps

A Aula 6 é a hora de unir as peças, da Aula 1 à Aula 5. Os três vídeos são **só de slides**, sem Codespace: 6.1 (incidentes e métricas), 6.2 (as peças do quebra-cabeça) e 6.3 (medindo a maturidade). A branch `aula-06-metricas` traz o projeto do fim da Aula 5, com o postmortem do faturamento e o script das métricas prontos.

Na Aula 1, o faturamento chegou errado na reunião: sem teste, com a regra só na cabeça de uma pessoa e com deploy feito à mão. Agora, cada peça está no projeto: testes com pytest e dbt (Aula 2), um push que testa e publica (Aula 3), padrão conferido pela máquina (Aula 4) e o conhecimento documentado e do time (Aula 5). E a mudança vira número: quanto tempo o time leva para se recuperar de uma falha.

**Para explorar por conta própria (opcional):** os comandos abaixo mostram, no Codespace, o antes e depois que os slides contam. Copie um bloco de cada vez, cole no terminal e confira o resultado.

### Antes de começar · entrar na branch da aula

```bash
# git reset --hard: descarta as mudanças feitas nos arquivos
# e volta tudo para o último commit salvo no Git
git reset --hard
# git clean: apaga os arquivos que o Git ainda não conhece (os criados na aula).
# O -f confirma que é para apagar e o -d inclui as pastas
git clean -fd
# git switch: troca para outra branch. Aqui, a branch da Aula 6
git switch aula-06-metricas
# Roda a ingestão: lê os CSVs da pasta data/ e grava no banco DuckDB
python -m src.ingestao
```

Resultado esperado: `1000`, `1000` e `3000` linhas carregadas.

### 6.1 · Incidentes e métricas

O vídeo 6.1 é só de slides.

### 6.2 · As peças do quebra-cabeça · para explorar: antes e depois no código

O caminho deste vídeo: **ver tudo o que mudou desde a Aula 1 → a regra corrigida → os testes → o pipeline → o padrão → a documentação → o postmortem, que liga a causa raiz ao teste.** Nada é criado: você só abre os arquivos.

**1. Ver tudo o que mudou desde a Aula 1.**

```bash
# git diff --stat: lista os arquivos que mudaram entre a Aula 1 e agora,
# com quantas linhas entraram (+) e saíram (-) em cada um.
# ':!README.md' deixa o README de fora, porque ele muda em toda aula
git diff --stat origin/aula-01-inicio -- . ':!README.md'
```

Resultado esperado: perto de 20 arquivos novos ou alterados. Na Aula 1 não havia testes, pipeline, padrão nem documentação: o projeto era só o código que funcionava.

**2. A regra do faturamento: a única linha que causou o erro.**

```bash
# git diff: mostra a diferença de um arquivo entre a Aula 1 e agora.
# A linha com - é a regra antiga; a linha com + é a regra corrigida
git diff origin/aula-01-inicio -- models/marts/fct_pedidos.sql
```

Resultado esperado: a linha antiga tirava só os cancelados, e a nova tira também os estornados. Para sair da tela, aperte **q**.

**3. Os testes (Aula 2) e o pipeline (Aula 3).**

```bash
# _marts.yml: os testes unitários da regra, inclusive o do estorno
code models/marts/_marts.yml
# pipeline.yml: a cada push, testa, publica no staging e na produção
code .github/workflows/pipeline.yml
```

No GitHub, abra a aba **Actions**: cada linha é uma execução do pipeline, verde ou vermelha. É esse histórico que o 6.3 vai medir.

**4. O padrão (Aula 4) e a documentação (Aula 5).**

```bash
# .pre-commit-config.yaml: o padrão do código, conferido pela máquina
code .pre-commit-config.yaml
# O ADR: por que a regra do faturamento é assim
code docs/adr/0002-regra-do-faturamento.md
# O runbook: o que fazer quando o número não bater de novo
code docs/runbooks/incidente-de-dados.md
```

**5. O postmortem: a história do incidente, sem culpados.** Ele já está pronto no projeto. Leia a causa raiz e as ações: cada ação foi feita numa aula, da 2 à 5.

```bash
# code: abre o postmortem do faturamento no editor
code docs/postmortems/2026-11-faturamento-divergente.md
```

**6. Conferir que a causa raiz virou teste.**

```bash
# dbt build: monta as tabelas e roda todos os testes, inclusive o do estorno
dbt build
```

Resultado esperado: `valor_total_ignora_estornados` com `PASS` e, no fim, `PASS=12`. O erro da reunião não passa de novo sem ser barrado.

### 6.3 · Medindo a maturidade · para explorar: as métricas do seu repositório

O caminho deste vídeo: **ler o script das métricas → rodar uma vez → ler os números: deploys por semana, lead time e MTTR → comparar com a Aula 1 na régua de maturidade.** O script já está pronto no projeto.

**1. Ler o script das métricas.** Ele lê as execuções do pipeline no GitHub, as mesmas da aba **Actions**, e calcula as três métricas. Veja as funções `deploys_por_semana`, `lead_time_minutos` e `recuperacao_minutos`.

```bash
# code: abre o script das métricas no editor
code scripts/metricas_dora.py
```

**2. Medir o time.**

```bash
# Roda o script: busca as execuções do pipeline no GitHub e calcula as métricas
python scripts/metricas_dora.py
```

Resultado esperado: o número de execuções (verdes e vermelhas), os deploys por semana, o lead time (alguns minutos, do commit à produção) e o MTTR, o tempo entre um vermelho e o verde seguinte. O vermelho é o que você provocou de propósito na Aula 3, quando a regra antiga voltou e os testes pararam a esteira. Os números dependem do que você rodou no seu repositório.

**3. Comparar com a Aula 1.** Na Aula 1, o erro só apareceu na reunião, e ninguém sabia quanto tempo o time levava para consertar. Agora o próprio pipeline avisa, e o tempo de recuperação é um número que o time acompanha.

### Depois de testar · deixar tudo pronto para gravar de novo

- **No GitHub:** as execuções da aba **Actions** alimentam as métricas. Não apague as execuções, principalmente as vermelhas: sem elas, o MTTR aparece como `sem dados ainda`.
- **No Codespace:** a aula não cria nada, mas, se algum arquivo foi alterado sem querer:

```bash
# Descarta as mudanças e volta tudo para o último commit
git reset --hard
git clean -fd
```

## Como abrir o ambiente

**Pelo navegador, sem instalar nada (recomendado):**

1. Escolha a branch da aula no seletor de branches do GitHub.
2. Clique em **Code → Codespaces → Create codespace**.
3. Espere o ambiente ficar pronto. Python 3.12, dbt, DuckDB e as demais ferramentas são instalados sozinhos.
4. Ao terminar de estudar, pare o codespace (menu Codespaces → Stop) para não gastar a sua cota gratuita.

**No seu computador:** instale Python 3.12 e Git, depois rode:

```bash
python -m venv .venv
source .venv/bin/activate          # no Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
export DBT_PROFILES_DIR=.          # no Windows: $env:DBT_PROFILES_DIR = "."
```

## Primeiros comandos

```bash
python -m src.ingestao   # carrega os CSVs da pasta data/ no DuckDB
dbt run                  # constrói os modelos
```

## Uma branch por aula

Cada branch guarda o projeto **como ele está no começo** da aula: o que é criado na aula, você cria junto.

| Branch | Estado do projeto |
| --- | --- |
| `aula-01-inicio` | Scripts funcionando, sem testes e sem CI. O faturamento chega errado na reunião |
| `aula-02-testes` | Começa com o erro e sem testes; na aula você cria os testes (pytest e dbt) e corrige a regra |
| `aula-03-ci-cd` | Testes da Aula 2 prontos; na aula você cria o pipeline (testes a cada push) e o `deploy.sh` (staging e produção) |
| `aula-04-padroes` | Pipeline da Aula 3 pronto; na aula você cria o pre-commit e o pipeline passa a conferir o padrão do código |
| `aula-05-lideranca` | Pipeline da Aula 4 pronto; na aula você documenta os modelos e cria o runbook do incidente |
| `aula-06-metricas` | Projeto do fim da Aula 5, com o postmortem e o script das métricas prontos; aula só de slides que une as peças e mede a maturidade (DORA e MTTR) |

## Estrutura

```text
dataops-curso-historia/
├── .devcontainer/     ambiente do Codespaces
├── .github/workflows/ o pipeline.yml, criado na Aula 3
├── data/              CSVs de origem
├── src/               ingestão e transformações em Python
├── models/            modelos dbt (staging e marts)
├── scripts/           faturamento, consultas e o deploy.sh
├── docs/              decisões do time (adr/), runbook (runbooks/) e o postmortem (postmortems/), mostrado na Aula 6
├── dbt_project.yml
├── profiles.yml
└── requirements.txt
```
