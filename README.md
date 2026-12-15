# dataops-curso-historia

Projeto prático do curso **Engenharia de Dados: DataOps, CI/CD e Liderança Técnica** (Alura), com Bruno Corrêa.

Ao longo das aulas, um pipeline de dados de uma loja (pedidos, clientes e produtos) sai do nível 1 de maturidade, com scripts que funcionam mas sem testes nem automação, e chega a um projeto com testes, CI/CD, padrões de código e métricas.

## O caso

Na reunião de resultados, o relatório mostrou um faturamento de outubro diferente do que o financeiro fechou, e ninguém soube explicar de onde veio o número. Você é o engenheiro de dados da loja: ao longo das aulas, vai investigar o erro, corrigir e garantir que ele não volte.

## Comandos da Aula 5 · Mentoria e liderança técnica

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. A branch `aula-05-lideranca` começa com o projeto do fim da Aula 4: o pipeline confere o padrão, testa e publica. São três vídeos: 5.1 só de slides e duas práticas, 5.2 (mentoria com pair programming) e 5.3 (organizando o knowledge sharing do time).

Na reunião, só uma pessoa sabia explicar a regra do faturamento. Se ela sai de férias, o time trava. Nesta aula, o conhecimento sai da cabeça de uma pessoa e vai para o projeto: a documentação dos modelos e o passo a passo do incidente.

### Antes de começar · entrar na branch da aula

```bash
# git reset --hard: descarta as mudanças feitas nos arquivos
# e volta tudo para o último commit salvo no Git
git reset --hard
# git clean: apaga os arquivos que o Git ainda não conhece (os criados na aula).
# O -f confirma que é para apagar e o -d inclui as pastas
git clean -fd
# git switch: troca para outra branch. Aqui, a branch da Aula 5
git switch aula-05-lideranca
# pre-commit install: liga o pre-commit, criado na Aula 4
pre-commit install
# Roda a ingestão e monta as tabelas, para a documentação ter dados
python -m src.ingestao
dbt build
```

Resultado esperado: `1000`, `1000` e `3000` linhas carregadas e `PASS=12`.

### 5.1 · O papel da liderança técnica

O vídeo 5.1 é só de slides, sem comandos.

### 5.2 · Mentoria com pair programming · prática 1 de 2

O caminho deste vídeo: **escrever a descrição de cada modelo, em par (uma pessoa dita, a outra digita) → gerar o site da documentação → ver a regra do faturamento escrita e o caminho do dado → enviar.**

**1. Criar uma branch de trabalho.**

```bash
# git switch -c: cria uma branch nova e já entra nela
git switch -c docs/conhecimento
```

**2. Documentar o staging.** Abra o arquivo, apague tudo (**Ctrl+A** e **Delete**), cole a versão abaixo e salve com **Ctrl+S**. A novidade são as linhas `description`.

```bash
# code: abre o arquivo de testes e documentação do staging
code models/staging/_staging.yml
```

Conteúdo completo do `models/staging/_staging.yml`:

```yaml
# Documentação e testes do staging: o dado da loja, padronizado.
# description: o texto que aparece no site da documentação (dbt docs)
version: 2

models:
  - name: stg_clientes
    description: Clientes da loja, um por linha, do jeito que vieram do cadastro.
    columns:
      - name: id_cliente
        description: Código único do cliente.
        data_tests:
          - unique
          - not_null
  - name: stg_pedidos
    description: Pedidos da loja com os tipos padronizados e o status em minúsculas.
    columns:
      - name: id_pedido
        description: Código único do pedido.
        data_tests:
          - unique
          - not_null
      - name: status
        description: Situação do pedido. Só entram aberto, pago, cancelado e estornado.
        data_tests:
          - accepted_values:
              arguments:
                values: ['aberto', 'pago', 'cancelado', 'estornado']
      - name: id_cliente
        description: Cliente que fez o pedido.
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_clientes')
                field: id_cliente
```

**3. Documentar o faturamento.** Faça o mesmo no `_marts.yml`. Aqui a regra do faturamento fica escrita para qualquer pessoa ler.

```bash
# code: abre o arquivo de testes e documentação do faturamento
code models/marts/_marts.yml
```

Conteúdo completo do `models/marts/_marts.yml`:

```yaml
# Documentação e testes do faturamento: a tabela que vai para a diretoria.
# A description escreve a regra do faturamento para qualquer pessoa ler,
# sem precisar abrir o SQL
version: 2

models:
  - name: fct_pedidos
    description: >
      Pedidos que entram no faturamento, com o valor total de cada um.
      Pedidos cancelados e estornados ficam de fora: é a regra que
      corrigimos depois da reunião.
    columns:
      - name: id_pedido
        description: Código único do pedido.
      - name: valor_total
        description: Quantidade vezes preço unitário, arredondado em 2 casas.

unit_tests:
  - name: valor_total_ignora_cancelados
    model: fct_pedidos
    given:
      - input: ref('stg_pedidos')
        rows:
          - {id_pedido: 1, quantidade: 2, preco_unitario: 10.0, status: 'pago'}
          - {id_pedido: 2, quantidade: 1, preco_unitario: 5.0,  status: 'cancelado'}
    expect:
      rows:
        - {id_pedido: 1, valor_total: 20.0}

  - name: valor_total_ignora_estornados
    model: fct_pedidos
    given:
      - input: ref('stg_pedidos')
        rows:
          - {id_pedido: 1, quantidade: 2, preco_unitario: 10.0, status: 'pago'}
          - {id_pedido: 6, quantidade: 1, preco_unitario: 89.9, status: 'estornado'}
    expect:
      rows:
        - {id_pedido: 1, valor_total: 20.0}
```

**4. Gerar e abrir a documentação.**

```bash
# dbt docs generate: lê os modelos e as descriptions e monta o site da documentação
dbt docs generate
# dbt docs serve: abre o site. O --port 8080 escolhe a porta
dbt docs serve --port 8080
```

Resultado esperado: o Codespace mostra um aviso para abrir a porta 8080 no navegador (ou abra pela aba **Portas**). No site, clique em `fct_pedidos`: aparece a descrição com a regra do faturamento. No canto de baixo, o ícone azul abre o **gráfico de linhagem**: `raw.pedidos → stg_pedidos → fct_pedidos`, o caminho do dado. Para voltar ao terminal, aperte **Ctrl+C**.

**5. Enviar.**

```bash
# git commit: salva as mudanças. O -a inclui os arquivos alterados.
# O pre-commit confere o padrão antes de salvar
git commit -am "docs: descricao dos modelos e da regra do faturamento"
# git push: envia a branch para o GitHub e dispara o pipeline.
# O -u liga a branch daqui à do GitHub, para os próximos push
git push -u origin docs/conhecimento
```

Resultado esperado: as conferências do pre-commit com `Passed` e, na aba **Actions**, o pipeline verde até a produção.

### 5.3 · Organizando o knowledge sharing do time · prática 2 de 2

O caminho deste vídeo: **ler o ADR da regra do faturamento (o porquê) → escrever o runbook do incidente (o que fazer quando der errado) → seguir o runbook para conferir que ele funciona → enviar.**

**1. Ler o ADR da regra do faturamento.** O ADR registra uma decisão do time e o porquê dela. O ADR 0002 já está no projeto desde a Aula 4 e escreve a regra que ninguém soube explicar na reunião.

```bash
# code: abre o ADR da regra do faturamento no editor (só para ler)
code docs/adr/0002-regra-do-faturamento.md
```

Repare nas três partes: **Contexto** (qual era o problema), **Decisão** (o que entra e o que fica de fora do faturamento) e **Consequências**. O ADR responde *por que* decidimos assim. O runbook, que você cria agora, responde *o que fazer* quando algo der errado.

**2. Criar o runbook.** O runbook é o passo a passo do plantão: o que fazer quando um número chegar errado. Ele nasce da investigação da Aula 1. O comando cria a pasta e abre um arquivo novo: cole o texto abaixo e salve com **Ctrl+S**.

```bash
# mkdir -p: cria a pasta docs/runbooks
mkdir -p docs/runbooks
# code: cria e abre o arquivo do runbook no editor
code docs/runbooks/incidente-de-dados.md
```

Conteúdo do `docs/runbooks/incidente-de-dados.md`:

````markdown
# Runbook · incidente de dados

O passo a passo para quem estiver de plantão quando um número chegar errado no relatório ou o pipeline ficar vermelho. Foi escrito a partir da investigação do faturamento de outubro.

## 1. Se um número chegou errado no relatório

Siga a ordem da investigação: o número, os arquivos, o banco, a regra e os testes.

1. **Reproduza o número.**

```bash
python -m src.ingestao
dbt build
python scripts/faturamento.py
```

2. **Olhe os arquivos.** Abra os CSVs em `data/` e procure o que mudou: um status novo, um valor estranho, uma linha repetida.
3. **Olhe o banco.** Confira o valor de cada status:

```bash
python scripts/consultar.py "select status, count(*) as pedidos, round(sum(quantidade * preco_unitario), 2) as valor from main.stg_pedidos group by status order by valor desc"
```

4. **Olhe a regra.** Leia o modelo que gera o número, `models/marts/fct_pedidos.sql`, e a decisão registrada em `docs/adr/0002-regra-do-faturamento.md`.
5. **Olhe os testes.** Se nenhum teste falhou, falta um teste. Crie o teste que pega o problema antes de corrigir.

## 2. Se o pipeline ficou vermelho

Abra a aba **Actions**, entre na execução vermelha e veja qual passo falhou:

| Passo que falhou | O que costuma ser | O que fazer |
| --- | --- | --- |
| Conferir o padrão do código | Código fora do padrão | Rode `pre-commit run --all-files` e faça o commit do que ele arrumar |
| Testar a regra em Python | Uma mudança quebrou a regra | Rode `pytest` e leia o teste que falhou |
| Montar as tabelas e rodar os testes do dbt | Um teste do dado ou da regra falhou | Siga o passo 1, a partir dos arquivos |
| staging ou producao | O mesmo, no banco do ambiente | Siga o passo 1, a partir dos arquivos |

Teste de dado falha quando **o dado mudou**, mesmo sem ninguém mexer no código.

## 3. Depois de resolver

Escreva o postmortem em `docs/postmortems/`, sem culpados. Toda causa raiz vira pelo menos um teste novo.
````

**3. Testar o runbook.** Um runbook só vale se funcionar. Rode os comandos dos passos 1 e 3 dele, como faria alguém de plantão.

```bash
# Passo 1 do runbook: reproduzir o número
python scripts/faturamento.py
# Passo 3 do runbook: o valor de cada status
python scripts/consultar.py "select status, count(*) as pedidos, round(sum(quantidade * preco_unitario), 2) as valor from main.stg_pedidos group by status order by valor desc"
```

Resultado esperado: `Faturamento de outubro: R$ 315.488,80 em 2411 pedidos` e a tabela com o valor de cada status, o `estornado` com `18251.0`.

**4. Enviar.** O runbook é um arquivo novo, então precisa do `git add`.

```bash
# git add: marca o arquivo novo para o commit
git add docs/runbooks/incidente-de-dados.md
# git commit: salva. O pre-commit confere também o texto (espaços e linha final)
git commit -m "docs: runbook do incidente de dados"
# git push: envia para o GitHub e dispara o pipeline
git push
```

Resultado esperado: o pipeline verde de novo. O conhecimento agora está no projeto, e não na cabeça de uma pessoa.

**5. Limpar.** Volta para a branch da aula e apaga a branch de trabalho, aqui e no GitHub.

```bash
# git switch: troca para a branch da Aula 5
git switch aula-05-lideranca
# git branch -D: apaga a branch de trabalho aqui no Codespace
git branch -D docs/conhecimento
# git push origin --delete: apaga a mesma branch no GitHub
git push origin --delete docs/conhecimento
```

### Depois de testar · deixar tudo pronto para gravar de novo

- **No GitHub:** confira em **Branches** que a `docs/conhecimento` foi apagada e, se quiser a aba **Actions** limpa, apague as execuções do ensaio (**…** → **Delete workflow run**).
- **No Codespace:**

```bash
# Descarta as mudanças e apaga os arquivos criados no ensaio
git reset --hard
git clean -fd
# Volta para a branch da aula
git switch aula-05-lideranca
# Apaga a branch de trabalho, se ela ainda existir (se não existir, só avisa)
git branch -D docs/conhecimento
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
| `aula-06-metricas` | Postmortem do faturamento divergente e métricas DORA |

## Estrutura

```text
dataops-curso-historia/
├── .devcontainer/     ambiente do Codespaces
├── .github/workflows/ o pipeline.yml, criado na Aula 3
├── data/              CSVs de origem
├── src/               ingestão e transformações em Python
├── models/            modelos dbt (staging e marts)
├── scripts/           faturamento, consultas e o deploy.sh
├── docs/              decisões do time (adr/) e, a partir da Aula 5, o runbook (runbooks/)
├── dbt_project.yml
├── profiles.yml
└── requirements.txt
```
