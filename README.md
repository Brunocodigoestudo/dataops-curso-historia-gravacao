# dataops-curso-historia

Projeto prático do curso **Engenharia de Dados: DataOps, CI/CD e Liderança Técnica** (Alura), com Bruno Corrêa.

Ao longo das aulas, um pipeline de dados de uma loja (pedidos, clientes e produtos) sai do nível 1 de maturidade, com scripts que funcionam mas sem testes nem automação, e chega a um projeto com testes, CI/CD, padrões de código e métricas.

## O caso

Na reunião de resultados, o relatório mostrou um faturamento de outubro diferente do que o financeiro fechou, e ninguém soube explicar de onde veio o número. Você é o engenheiro de dados da loja: ao longo das aulas, vai investigar o erro, corrigir e garantir que ele não volte.

## Roteiro de gravação · comandos de todas as aulas

Esta é a cópia de gravação. Aqui estão os comandos das 6 aulas, na ordem. Cada branch também tem no README só os comandos da própria aula.

- [Aula 1 · Princípios de DataOps](#aula-01-inicio)
- [Aula 2 · Testes automatizados](#aula-02-testes)
- [Aula 3 · CI/CD para pipelines de dados](#aula-03-ci-cd)
- [Aula 4 · Padrões técnicos e code review](#aula-04-padroes)
- [Aula 5 · Mentoria e liderança técnica](#aula-05-lideranca)
- [Aula 6 · Medindo a transformação DataOps](#aula-06-metricas)

<a name="aula-01-inicio"></a>

### Aula 1 · Princípios de DataOps

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. O comando `code` abre o arquivo no editor.

#### 1.4 · O ambiente no Codespaces

**1. Criar o ambiente.** No GitHub, escolha a branch `aula-01-inicio` e clique em **Code → Codespaces → Create codespace**. Espere o terminal aparecer.

**2. Ver a receita do ambiente.** Mostra a imagem com Python 3.12, o comando que instala as dependências e a variável que faz o dbt achar o `profiles.yml`.

```bash
code .devcontainer/devcontainer.json
```

**3. Ver as versões fixadas.** Cada ferramenta tem a versão travada, para todo mundo ter o mesmo resultado.

```bash
code requirements.txt
```

**4. Conferir as versões instaladas.** Mostra a versão do Python e do dbt que o ambiente instalou.

```bash
python --version
dbt --version
```

Resultado esperado: `Python 3.12` e `dbt 1.12.6`. Se aparecer um aviso de versão mais nova, tudo bem: a versão foi fixada de propósito.

**5. Ao terminar de estudar.** Pare o codespace no menu **Codespaces → Stop**, para não gastar a cota gratuita.

#### 1.5 · Régua de maturidade

O faturamento chegou errado na reunião e ninguém sabe por quê. Antes de mexer em qualquer coisa, o engenheiro de dados investiga, nesta ordem: o número, os arquivos, o banco, a regra e os testes.

**1. Reproduzir o problema.** O primeiro comando carrega os CSVs no banco. O segundo constrói os modelos do dbt. O terceiro mostra o faturamento que foi para o relatório.

```bash
python -m src.ingestao
dbt run
python scripts/faturamento.py
```

Resultado esperado: `1000` clientes, `1000` produtos e `3000` pedidos carregados, `PASS=3` no dbt e `Faturamento de outubro: R$ 333.739,80 em 2546 pedidos`. O pipeline roda sem erro, mas o financeiro fechou `R$ 315.488,80`.

**2. Olhar os arquivos.** O que chegou da origem: 3 mil pedidos de outubro. Não dá para conferir no olho, por isso o próximo passo é perguntar ao banco.

```bash
code data/pedidos.csv
```

**3. Olhar o banco.** O primeiro comando conta os pedidos de cada status na camada `raw`, do jeito que chegaram. O segundo mostra desde quando chega o status novo.

```bash
python scripts/consultar.py "select status, count(*) as pedidos from raw.pedidos group by status order by status"
python scripts/consultar.py "select min(criado_em) as primeiro_estorno from raw.pedidos where status = 'estornado'"
```

Resultado esperado: aberto 328, cancelado 454, estornado 135 e pago 2083, somando os 3000 pedidos. O dado chegou inteiro, então o problema não está na ingestão. Existe um status que ninguém conhecia, `estornado`, e ele começou a chegar em `2026-10-20` sem ninguém avisar.

**4. Seguir o caminho do dado.** A ingestão lê cada CSV e grava na camada `raw`. O staging padroniza: converte a data e deixa o status em minúsculo.

```bash
code src/ingestao.py
code models/staging/stg_pedidos.sql
```

**5. Olhar a regra de negócio.** Valor total é quantidade vezes preço, e só o pedido cancelado sai do faturamento. A regra não sabe o que é estorno.

```bash
code models/marts/fct_pedidos.sql
```

**6. Confirmar a suspeita.** Soma o valor dos pedidos de cada status.

```bash
python scripts/consultar.py "select status, count(*) as pedidos, round(sum(quantidade * preco_unitario), 2) as valor from main.stg_pedidos group by status order by status"
```

Resultado esperado: os estornados somam `18251.0`. É exatamente a diferença entre `R$ 333.739,80` e `R$ 315.488,80`: dinheiro que voltou para o cliente foi somado no faturamento.

**7. Olhar os testes.** Procura a pasta de testes do projeto.

```bash
ls tests
```

Resultado esperado: `No such file or directory`. Não existe nenhum teste, por isso nada avisou antes da reunião.

**8. Avaliar na régua.** A avaliação é feita nos slides da aula: volte para a apresentação.

Branch desta aula: `aula-01-inicio`.

---

<a name="aula-02-testes"></a>

### Aula 2 · Testes automatizados

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. Nesta aula você trabalha na própria branch `aula-02-testes`. Ela começa do jeito que estava no dia da reunião: a regra do faturamento ainda soma os estornos e não existe nenhum teste. Você cria os testes, eles mostram o erro, você corrige uma linha e os testes confirmam a correção.

#### 2.1 · Fundamentos de testes

O vídeo 2.1 é só de slides, sem comandos.

#### 2.2 · O primeiro teste com pytest · prática 1 de 2

O caminho deste vídeo: **ver o erro da reunião → achar de onde vem a diferença → criar um teste que barra esse erro → o teste fica vermelho → corrigir a regra → o teste fica verde.**

**1. Trocar para a branch da Aula 2.** Se você está no Codespace da Aula 1, troque de branch. Se preferir, abra um Codespace novo direto na branch `aula-02-testes`.

```bash
# git switch: troca para outra branch. Aqui, a branch da Aula 2
git switch aula-02-testes
```

Resultado esperado: `Switched to a new branch 'aula-02-testes'` (ou `Switched to branch`). Se aparecer um erro dizendo que arquivos seriam sobrescritos, rode `git reset --hard` e tente de novo.

**2. Ver o erro da reunião.** Rode o pipeline do jeito que ele estava no dia da reunião. A ingestão roda duas vezes de propósito: se ela duplicasse os pedidos, o faturamento dobraria.

```bash
# Roda a ingestão: lê os CSVs da pasta data/ e grava no banco DuckDB
# na camada raw, que guarda o dado bruto, do jeito que chegou
python -m src.ingestao
# Roda a ingestão de novo, em duplicidade: se o número de linhas não dobrar,
# rodar duas vezes não estraga o dado
python -m src.ingestao
# dbt run: monta as tabelas do dbt: o staging (dado padronizado)
# e o fct_pedidos (a tabela do faturamento)
dbt run
# Mostra o faturamento do mês: soma o valor dos pedidos do fct_pedidos,
# o mesmo número que vai para o relatório da diretoria
python scripts/faturamento.py
```

Resultado esperado: `1000`, `1000` e `3000` linhas carregadas **nas duas vezes** (nada duplicou), `PASS=3` e `Faturamento de outubro: R$ 333.739,80 em 2546 pedidos`. É o número errado da reunião: o financeiro fechou `R$ 315.488,80`.

**3. Ver de onde vem a diferença.** Esta consulta soma o valor dos pedidos por status, direto no banco.

```bash
# consultar.py: roda uma consulta SQL no banco DuckDB e mostra o resultado.
# A consulta soma quantidade x preço de cada status, na tabela stg_pedidos
# (os pedidos já padronizados). group by status: uma linha por status
python scripts/consultar.py "select status, count(*) as pedidos, round(sum(quantidade * preco_unitario), 2) as valor from main.stg_pedidos group by status order by valor desc"
```

Resultado esperado: `estornado` com `135` pedidos e `18251.0`. É exatamente a diferença da reunião: R$ 333.739,80 − R$ 315.488,80 = R$ 18.251,00. Os estornos estão entrando no faturamento.

**4. Ler a regra do faturamento em Python.** A função recebe uma lista de pedidos e devolve só os que entram no faturamento. Repare que ela só tira os cancelados: os estornados entram na conta, e é daí que vem a diferença.

```bash
# code: abre um arquivo no editor.
# transformacoes.py: a regra do faturamento escrita em Python
code src/transformacoes.py
```

**5. Criar a pasta de testes.** O `mkdir` cria a pasta `tests`. O `touch` cria o arquivo vazio `__init__.py`, que avisa o Python que a pasta faz parte do projeto.

```bash
# mkdir: cria uma pasta. Aqui, a pasta tests, onde ficam os testes.
# O -p evita erro se a pasta já existir
mkdir -p tests
# touch: cria um arquivo vazio.
# __init__.py: marca a pasta tests como um pacote do Python. Com ele, o pytest
# consegue achar o código da pasta src/. Sem ele, o teste dá erro de import
touch tests/__init__.py
```

**6. Criar o arquivo de testes.** O comando abre um arquivo novo no editor. Cole o código abaixo, já comentado, e salve com **Ctrl+S**.

```bash
# code: como o arquivo ainda não existe, cria e abre ele no editor.
# test_transformacoes.py: os testes da regra do faturamento.
# Cole o código e salve com Ctrl+S
code tests/test_transformacoes.py
```

```python
# Testes da regra de faturamento (src/transformacoes.py).
# Cada teste monta pedidos de exemplo, passa pela regra
# e confere se o resultado é o esperado.

from src.transformacoes import calcular_valor_total


def test_calcula_valor_total():
    # Um pedido pago: 2 unidades de R$ 10,50.
    pedidos = [{"quantidade": 2, "preco_unitario": 10.5, "status": "pago"}]
    resultado = calcular_valor_total(pedidos)
    # O valor total tem que ser quantidade x preço: R$ 21,00.
    assert resultado[0]["valor_total"] == 21.0


def test_remove_pedidos_cancelados():
    # Pedido cancelado não é venda: não pode entrar no faturamento.
    pedidos = [{"quantidade": 1, "preco_unitario": 5, "status": "cancelado"}]
    # A lista vazia mostra que a regra tirou o pedido.
    assert calcular_valor_total(pedidos) == []


def test_remove_pedidos_estornados():
    # O ERRO DA REUNIÃO: o estorno é dinheiro que voltou para o cliente.
    # A regra antiga somava o estorno, e o faturamento foi para mais.
    # Este teste garante que o erro não volta.
    pedidos = [{"quantidade": 1, "preco_unitario": 89.9, "status": "estornado"}]
    assert calcular_valor_total(pedidos) == []
```

**7. Rodar os testes.** O `pytest` procura os testes da pasta `tests/` e roda um por um. O `-v` mostra o nome de cada teste.

```bash
# pytest: procura os arquivos test_*.py da pasta tests e roda cada teste.
# O -v (verbose) mostra o nome de cada teste e se passou ou falhou
pytest -v
```

Resultado esperado: `1 failed, 2 passed`. O teste que falhou é o `test_remove_pedidos_estornados`: o teste provou o erro da reunião.

**8. Corrigir a regra.** Em `src/transformacoes.py`, troque a linha

```python
        if p["status"] != "cancelado"
```

por

```python
        if p["status"] not in ("cancelado", "estornado")
```

Salve e rode os testes de novo.

```bash
# pytest: procura os arquivos test_*.py da pasta tests e roda cada teste.
# O -v (verbose) mostra o nome de cada teste e se passou ou falhou
pytest -v
```

Resultado esperado: `3 passed`. A regra foi corrigida, e o teste confirma.

#### 2.3 · Testando dados com dbt · prática 2 de 2

**1. Criar o teste da regra do faturamento no dbt.** Abre um arquivo novo. Cole o código abaixo e salve com **Ctrl+S**. Cada unit test inventa alguns pedidos e confere o que o `fct_pedidos` devolve.

```bash
# code: cria e abre o arquivo no editor.
# _marts.yml: os unit tests da regra do faturamento no dbt.
# Cole o código e salve com Ctrl+S
code models/marts/_marts.yml
```

```yaml
# Testes da regra do faturamento no dbt (unit tests).
# Cada teste inventa alguns pedidos, roda o fct_pedidos com eles
# e confere se o resultado é o esperado.
version: 2

unit_tests:
  # Pedido cancelado não é venda: só o pedido pago pode aparecer.
  - name: valor_total_ignora_cancelados
    model: fct_pedidos
    given:
      - input: ref('stg_pedidos')
        rows:
          - {id_pedido: 1, quantidade: 2, preco_unitario: 10.0, status: 'pago'}
          - {id_pedido: 2, quantidade: 1, preco_unitario: 5.0, status: 'cancelado'}
    expect:
      rows:
        - {id_pedido: 1, valor_total: 20.0}

  # O ERRO DA REUNIÃO: o estorno é dinheiro que voltou para o cliente.
  # Só o pedido pago pode aparecer no faturamento.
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

**2. Criar o teste do dado real.** Abre outro arquivo novo. Cole o código abaixo e salve com **Ctrl+S**. Ele confere os pedidos que chegaram: sem repetidos, sem vazios e só com os status que a loja conhece.

```bash
# code: cria e abre o arquivo no editor.
# _staging.yml: os testes do dado real, que conferem os pedidos que chegaram.
# Cole o código e salve com Ctrl+S
code models/staging/_staging.yml
```

```yaml
# Testes do dado real (data tests): conferem os pedidos que chegaram
# toda vez que o pipeline roda.
version: 2

models:
  - name: stg_pedidos
    columns:
      # Cada pedido aparece uma vez só e nunca fica vazio.
      - name: id_pedido
        data_tests:
          - unique
          - not_null
      # O porteiro: só entram os status que a loja conhece.
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: ['aberto', 'pago', 'cancelado', 'estornado']
```

**3. Rodar modelos e testes juntos.** O `dbt build` monta as tabelas e roda os testes no mesmo comando, na ordem certa.

| Comando | O que faz |
|---|---|
| `dbt run` | Só monta as tabelas (`stg_pedidos` e `fct_pedidos`). Não testa nada. |
| `dbt test` | Só roda os testes. |
| `dbt build` | Faz os dois, um passo de cada vez. |

A ordem do `dbt build` neste projeto:

1. Monta o `stg_pedidos`, os pedidos padronizados.
2. Roda o teste do dado real nele: sem pedido repetido, sem campo vazio e só os status que a loja conhece.
3. Roda o unit test da regra do faturamento.
4. Só então monta o `fct_pedidos`, a tabela do faturamento.

Se um teste falha, o dbt não monta a tabela que depende dele e marca essa tabela como `SKIP`. Assim o número errado não chega ao relatório. Pense numa cozinha: o `dbt run` só cozinha, e o `dbt build` prova cada ingrediente antes de ir para a panela.

```bash
# dbt build: monta as tabelas e roda os testes, na ordem certa.
# Se um teste falha, o dbt não monta o que depende dele (SKIP)
dbt build
```

Resultado esperado: `FAIL 1` no unit test `valor_total_ignora_estornados` e `ERROR=1`. O teste pegou o erro da reunião: o pedido estornado entrou no faturamento.

**4. Corrigir a regra do faturamento no dbt.** Abra o `fct_pedidos.sql`:

```bash
# code: abre um arquivo no editor.
# fct_pedidos.sql: a regra do faturamento escrita em SQL, no dbt
code models/marts/fct_pedidos.sql
```

Troque a linha

```sql
where status != 'cancelado'
```

por

```sql
where status not in ('cancelado', 'estornado')
```

Salve e rode de novo:

```bash
# dbt build: monta as tabelas e roda os testes, na ordem certa.
# Se um teste falha, o dbt não monta o que depende dele (SKIP)
dbt build
# Mostra o faturamento do mês: soma o valor dos pedidos do fct_pedidos,
# o mesmo número que vai para o relatório da diretoria
python scripts/faturamento.py
```

Resultado esperado: `PASS=8` e `Faturamento de outubro: R$ 315.488,80 em 2411 pedidos`. O número agora bate com o financeiro.

Branch desta aula: `aula-02-testes`.

---

<a name="aula-03-ci-cd"></a>

### Aula 3 · CI/CD para pipelines de dados

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. A branch `aula-03-ci-cd` já tem os testes da Aula 2 e a regra corrigida, mas **nenhuma automação**: você cria o pipeline na aula. São três vídeos: 3.1 só de slides e duas práticas, 3.2 (o robô que testa sozinho) e 3.3 (o robô que publica sozinho).

Na Aula 2 você criou os testes, mas publicar com segurança ainda exige fazer tudo à mão e na ordem certa: rodar os testes, carregar os dados, rodar o dbt, publicar no staging e depois na produção. É fácil pular um passo, principalmente o teste. Nesta aula, **uma ação só, o `push`, dispara tudo na ordem**: testa, publica no staging e publica na produção. Você continua decidindo quando publicar, mas não consegue mais pular o teste: se um teste falhar, nada é publicado.

Para o aluno: para o GitHub rodar o pipeline, você precisa de uma cópia do repositório na sua conta. Clique em **Fork**, desmarque **Copy the main branch only** (para vir com todas as branches) e, na aba **Actions** da sua cópia, habilite os workflows.

#### Antes de começar · entrar na branch da aula

Na Aula 2 você criou os testes e corrigiu a regra no seu Codespace. A branch da Aula 3 já começa com tudo isso pronto. O `git reset --hard` descarta as correções feitas à mão, e o `git clean -fd` apaga os arquivos de teste criados na aula, para a troca de branch funcionar.

```bash
# git reset --hard: descarta as mudanças feitas nos arquivos
# e volta tudo para o último commit salvo no Git
git reset --hard
# git clean: apaga os arquivos que o Git ainda não conhece (os criados na aula).
# O -f confirma que é para apagar e o -d inclui as pastas
git clean -fd
# git switch: troca para outra branch. Aqui, a branch da Aula 3
git switch aula-03-ci-cd
# Roda a ingestão: lê os CSVs da pasta data/ e grava no banco DuckDB
# na camada raw, que guarda o dado bruto, do jeito que chegou
python -m src.ingestao
```

Resultado esperado: `Switched to a new branch 'aula-03-ci-cd'` (ou `Switched to branch`) e `1000`, `1000` e `3000` linhas carregadas.

#### 3.1 · Integração e entrega contínuas

O vídeo 3.1 é só de slides, sem comandos.

#### 3.2 · O robô que testa sozinho · prática 1 de 2

O caminho deste vídeo: **criar o pipeline → enviar o código → os testes rodam sozinhos (verde) → trazer o erro da reunião de volta → vermelho, sozinho → desfazer → verde de novo.**

**1. Criar uma branch de trabalho.** Você trabalha numa branch só sua, para não mexer na branch da aula.

```bash
# git switch -c: cria uma branch nova e já entra nela.
# automacao/pipeline: o nome da branch de trabalho
git switch -c automacao/pipeline
```

**2. Criar o arquivo do pipeline.** O GitHub procura as automações na pasta `.github/workflows`. O comando `code` abre um arquivo novo no editor: cole o código abaixo, já comentado, e salve com **Ctrl+S**.

```bash
# mkdir: cria uma pasta. O -p cria também a pasta .github, que ainda não existe.
# .github/workflows: a pasta onde o GitHub procura as automações
mkdir -p .github/workflows
# code: como o arquivo ainda não existe, cria e abre ele no editor.
# pipeline.yml: o arquivo com as instruções que o GitHub vai seguir sozinho
code .github/workflows/pipeline.yml
```

Conteúdo do `.github/workflows/pipeline.yml`:

```yaml
# Pipeline do faturamento: roda os testes sozinho, toda vez que alguém envia código.
name: Pipeline do faturamento

# on: o gatilho, o evento que faz o pipeline começar.
# push: toda vez que alguém envia commits para o GitHub
on:
  push:

# jobs: os conjuntos de tarefas. Por enquanto, um só: os testes.
jobs:
  testes:
    runs-on: ubuntu-latest           # a máquina: um Linux novo e vazio a cada execução
    env:
      DBT_PROFILES_DIR: .            # usa o profiles.yml da raiz do projeto
      DUCKDB_PATH: ci.duckdb         # um banco só dos testes, criado do zero
    # steps: os passos, na ordem em que acontecem.
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip                 # guarda os pacotes para a próxima vez ser mais rápida
      - name: Instalar as dependências (dbt, pytest...)
        run: pip install -r requirements.txt
      - name: Testar a regra em Python (pytest)
        run: pytest -v
      - name: Carregar os dados (a máquina começa vazia)
        run: python -m src.ingestao
      - name: Montar as tabelas e rodar os testes do dbt
        run: dbt build --target ci
```

**3. Enviar o código e ver os testes rodarem sozinhos.** Uma ação só: o `push` é o gatilho, e o resto acontece na ordem.

```bash
# git add: marca a pasta nova para entrar no próximo commit
git add .github
# git commit: salva as mudanças no Git. O -m traz a mensagem do commit
git commit -m "ci: testes rodando sozinhos a cada push"
# git push: envia a branch para o GitHub (origin).
# O -u liga a branch daqui à do GitHub, para os próximos push
git push -u origin automacao/pipeline
```

No GitHub, abra a aba **Actions**. Resultado esperado: o **Pipeline do faturamento** aparece rodando sozinho. Clique nele e no job **testes** para ver cada passo. Em cerca de 1 minuto, fica **verde**.

> **Se o `git push` for recusado com uma mensagem sobre `workflow`:** a sua credencial não tem permissão para enviar arquivos de automação. Crie o arquivo direto no GitHub: na sua branch `automacao/pipeline`, clique em **Add file → Create new file**, digite o nome `.github/workflows/pipeline.yml`, cole o código e clique em **Commit changes**. Depois rode `git pull` no Codespace.
>
> **Se nada aparecer na aba Actions:** no fork, as automações começam desligadas. Na aba **Actions**, clique para habilitar os workflows e envie de novo.

**4. Trazer o erro da reunião de volta, de propósito.** O `git checkout` copia a regra antiga do faturamento, da Aula 1, que soma os estornos.

```bash
# git checkout origem -- arquivo: copia um arquivo de outra branch para cá.
# Aqui, o fct_pedidos.sql da Aula 1, com a regra antiga do dia da reunião
git checkout origin/aula-01-inicio -- models/marts/fct_pedidos.sql
# git commit: salva a mudança. O -a inclui os arquivos alterados
git commit -am "test: regra antiga do faturamento de volta"
# git push: envia para o GitHub, e o pipeline roda sozinho de novo
git push
```

Resultado esperado: na aba **Actions**, o pipeline fica **vermelho**, sozinho. O passo **Montar as tabelas e rodar os testes do dbt** falhou. No log aparece o `FAIL` do unit test `valor_total_ignora_estornados`: o erro da reunião foi pego antes de chegar em qualquer lugar.

**5. Desfazer o erro.** O `git revert` cria um commit que desfaz o anterior.

```bash
# git revert: cria um commit novo que desfaz o último commit (HEAD).
# O --no-edit usa a mensagem padrão, sem abrir o editor
git revert HEAD --no-edit
# git push: envia a correção, e o pipeline roda sozinho de novo
git push
```

Resultado esperado: o pipeline fica **verde** de novo.

#### 3.3 · O robô que publica sozinho · prática 2 de 2

O caminho deste vídeo: **ver um banco para cada ambiente → transformar o deploy manual num script, o `deploy.sh` → testar no Codespace → acrescentar o staging e a produção ao pipeline → enviar → testes, staging e produção rodam sozinhos, um depois do outro → trazer o erro de volta → os testes param a esteira e nada é publicado.**

**1. Ver um banco para cada ambiente.** O `profiles.yml` já tem um banco separado para cada ambiente: o seu Codespace, os testes, o staging e a produção.

```bash
# profiles.yml: diz ao dbt qual banco usar em cada ambiente
# (dev, ci, staging e production): um banco separado para cada um
code profiles.yml
```

**2. Criar o `deploy.sh`.** Até hoje, publicar era feito à mão, comando por comando. O `deploy.sh` vira a receita desse passo a passo, e é ela que o robô vai seguir. O comando abre um arquivo novo no editor: cole o código abaixo, já comentado, e salve com **Ctrl+S**.

```bash
# code: como o arquivo ainda não existe, cria e abre ele no editor.
# deploy.sh: o script de deploy, a receita para publicar o faturamento
code scripts/deploy.sh
```

Conteúdo do `scripts/deploy.sh`:

```bash
#!/usr/bin/env bash
# deploy.sh: a receita do deploy. Faz, em ordem, o que antes era feito à mão
# para publicar o faturamento: carregar os dados, montar as tabelas, conferir o número.
# Uso: bash scripts/deploy.sh staging   ou   bash scripts/deploy.sh production

# Para o script no primeiro erro: se um passo falhar, nada depois dele roda
set -euo pipefail

# $1 é a palavra escrita depois do nome do script: staging ou production
AMBIENTE="$1"
# Usa o profiles.yml da raiz do projeto
export DBT_PROFILES_DIR=.
# Um banco para cada ambiente: staging.duckdb ou production.duckdb
export DUCKDB_PATH="${AMBIENTE}.duckdb"

# 1. Carrega os CSVs no banco do ambiente
python -m src.ingestao
# 2. Monta as tabelas e roda os testes do dbt, no banco do ambiente
dbt build --target "$AMBIENTE"
# 3. Mostra o faturamento que foi publicado
python scripts/faturamento.py
echo "Deploy em $AMBIENTE concluído."
```

**3. Testar o deploy no Codespace.** Antes de entregar a receita para o robô, confira que ela funciona.

```bash
# bash: roda o script. staging é o ambiente escolhido (banco staging.duckdb)
bash scripts/deploy.sh staging
```

Resultado esperado: `PASS=12`, `Faturamento de outubro: R$ 315.488,80 em 2411 pedidos` e `Deploy em staging concluído.`

**4. Acrescentar o staging e a produção ao pipeline.** Abra o `pipeline.yml`, apague tudo (**Ctrl+A** e **Delete**), cole a versão completa abaixo e salve com **Ctrl+S**. Os dois jobs novos ficam no fim do arquivo. O `needs` faz cada um esperar o anterior passar.

```bash
# code: abre o arquivo do pipeline no editor
code .github/workflows/pipeline.yml
```

Conteúdo completo do `.github/workflows/pipeline.yml`:

```yaml
# Pipeline do faturamento: a cada envio de código, testa, publica no staging
# e publica na produção. Uma ação só dispara tudo, e nada é publicado sem passar nos testes.
name: Pipeline do faturamento

# on: o gatilho, o evento que faz o pipeline começar.
# push: toda vez que alguém envia commits para o GitHub
on:
  push:

# jobs: os conjuntos de tarefas. Três, um depois do outro:
# testes → staging → producao
jobs:
  testes:
    runs-on: ubuntu-latest           # a máquina: um Linux novo e vazio a cada execução
    env:
      DBT_PROFILES_DIR: .            # usa o profiles.yml da raiz do projeto
      DUCKDB_PATH: ci.duckdb         # um banco só dos testes, criado do zero
    # steps: os passos, na ordem em que acontecem.
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip                 # guarda os pacotes para a próxima vez ser mais rápida
      - name: Instalar as dependências (dbt, pytest...)
        run: pip install -r requirements.txt
      - name: Testar a regra em Python (pytest)
        run: pytest -v
      - name: Carregar os dados (a máquina começa vazia)
        run: python -m src.ingestao
      - name: Montar as tabelas e rodar os testes do dbt
        run: dbt build --target ci

  # Job 2: publica no staging, o ensaio da produção.
  # needs: só começa se o job testes passou. Teste vermelho = staging nem começa.
  staging:
    needs: testes
    runs-on: ubuntu-latest           # outra máquina nova e vazia: por isso prepara tudo de novo
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - name: Instalar as dependências
        run: pip install -r requirements.txt
      - name: Publicar no staging
        run: bash scripts/deploy.sh staging

  # Job 3: publica na produção, o que a diretoria usa.
  # needs: só começa se o staging passou. Não dá para pular o teste.
  producao:
    needs: staging
    runs-on: ubuntu-latest
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - name: Instalar as dependências
        run: pip install -r requirements.txt
      - name: Publicar na produção
        run: bash scripts/deploy.sh production
```

**5. Enviar e ver a esteira rodar sozinha.** O `deploy.sh` é um arquivo novo, então ele precisa do `git add`: o `-a` do commit só pega arquivos que o Git já conhece.

```bash
# git add: marca o arquivo novo, o deploy.sh, para entrar no commit
git add scripts/deploy.sh
# git commit: salva as mudanças. O -a inclui o pipeline.yml alterado
# e o -m traz a mensagem do commit
git commit -am "cd: publica no staging e na producao sozinho"
# git push: envia para o GitHub e dispara o pipeline
git push
```

Resultado esperado: na aba **Actions**, os três jobs aparecem em linha, **testes → staging → producao**, e ficam verdes um depois do outro, em cerca de 2 minutos. No log do job **producao**, aparecem `Faturamento de outubro: R$ 315.488,80 em 2411 pedidos` e `Deploy em production concluído.`: com um push só, o número certo chegou na produção, e só depois de passar nos testes.

**6. Trazer o erro da reunião de volta.**

```bash
# Copia de novo a regra antiga da Aula 1, salva e envia
git checkout origin/aula-01-inicio -- models/marts/fct_pedidos.sql
git commit -am "test: regra antiga de volta, agora com deploy"
git push
```

Resultado esperado: o job **testes** fica **vermelho**, e o **staging** e a **producao** nem começam (aparecem como pulados, *skipped*). O número errado não chega na produção.

**7. Limpar.** Volta para a branch da aula e apaga a branch de trabalho, aqui e no GitHub.

```bash
# git switch: troca para outra branch. Aqui, a branch da Aula 3
git switch aula-03-ci-cd
# git branch -D: apaga a branch de trabalho aqui no Codespace.
# O -D apaga mesmo sem ela ter entrado na branch principal
git branch -D automacao/pipeline
# git push origin --delete: apaga a mesma branch no GitHub
git push origin --delete automacao/pipeline
```

#### Depois de testar · deixar tudo pronto para gravar de novo

Se você ensaiou a aula, desfaça tudo para a gravação começar do zero.

- **No GitHub:** confira em **Branches** que a `automacao/pipeline` foi apagada. Na aba **Actions**, as execuções do ensaio ficam no histórico. Se quiser a aba limpa, abra cada execução, clique em **...** e em **Delete workflow run**.
- **No Codespace:**

```bash
# Descarta as mudanças nos arquivos e apaga os arquivos criados no ensaio
git reset --hard
git clean -fd
# Volta para a branch da aula
git switch aula-03-ci-cd
# Apaga a branch de trabalho, se ela ainda existir (se não existir, só avisa)
git branch -D automacao/pipeline
```

Branch desta aula: `aula-03-ci-cd`.

---

<a name="aula-04-padroes"></a>

### Aula 4 · Padrões técnicos e code review

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. A branch `aula-04-padroes` começa com o projeto do fim da Aula 3: o `pipeline.yml` (testes → staging → produção) e o `deploy.sh` prontos. São três vídeos: 4.1 só de slides e duas práticas, 4.2 (a máquina arruma o padrão antes do commit) e 4.3 (o pipeline confere o padrão).

O pipeline já garante que a regra e o dado estão certos. Mas cada pessoa do time escreve o código de um jeito: espaço, vírgula, maiúscula, quebra de linha. Na revisão, o time perde tempo discutindo formato, e não a regra. Nesta aula, a máquina cuida do padrão do código, e quem revisa olha só o que importa.

#### Antes de começar · entrar na branch da aula

```bash
# git reset --hard: descarta as mudanças feitas nos arquivos
# e volta tudo para o último commit salvo no Git
git reset --hard
# git clean: apaga os arquivos que o Git ainda não conhece (os criados na aula).
# O -f confirma que é para apagar e o -d inclui as pastas
git clean -fd
# git switch: troca para outra branch. Aqui, a branch da Aula 4
git switch aula-04-padroes
# Roda a ingestão: lê os CSVs da pasta data/ e grava no banco DuckDB
python -m src.ingestao
```

Resultado esperado: `Switched to a new branch 'aula-04-padroes'` (ou `Switched to branch`) e `1000`, `1000` e `3000` linhas carregadas.

#### 4.1 · Padrões e code review

O vídeo 4.1 é só de slides, sem comandos.

#### 4.2 · A máquina arruma o padrão · prática 1 de 2

O caminho deste vídeo: **criar a configuração do pre-commit → rodar em todos os arquivos → ver o que ele arrumou sozinho → salvar com um commit, que agora passa pela conferência.**

**1. Criar uma branch de trabalho.**

```bash
# git switch -c: cria uma branch nova e já entra nela.
# padroes/pre-commit: o nome da branch de trabalho
git switch -c padroes/pre-commit
```

**2. Criar a configuração do pre-commit.** O pre-commit confere o código antes de cada commit. O arquivo diz quais conferências rodar. O comando abre um arquivo novo no editor: cole o código abaixo, já comentado, e salve com **Ctrl+S**.

```bash
# code: como o arquivo ainda não existe, cria e abre ele no editor.
# .pre-commit-config.yaml: a lista de conferências do pre-commit
code .pre-commit-config.yaml
```

Conteúdo do `.pre-commit-config.yaml`:

```yaml
# pre-commit: confere e arruma o padrão do código antes de cada commit.
# Cada repo é uma ferramenta; cada hook é uma verificação.
repos:
  # Higiene: conferências básicas que valem para qualquer arquivo do projeto
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      # Apaga os espaços sobrando no fim das linhas (invisíveis, mas sujam o histórico)
      - id: trailing-whitespace
      # Garante que todo arquivo termina com uma linha em branco, como pede o padrão
      - id: end-of-file-fixer
      # Confere se os arquivos .yml estão bem escritos (um recuo errado quebra o pipeline)
      - id: check-yaml
      # Barra arquivos grandes demais, como um CSV pesado commitado sem querer
      - id: check-added-large-files
      # Barra chave privada (senha de acesso) esquecida no código
      - id: detect-private-key

  # ruff: o padrão do Python. O ruff-check procura erros e arruma o que der (--fix);
  # o ruff-format deixa espaços, aspas e quebras de linha no mesmo estilo
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.3
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format

  # sqlfluff: o padrão do SQL, como as palavras-chave sempre do mesmo jeito
  - repo: https://github.com/sqlfluff/sqlfluff
    rev: 4.5.0
    hooks:
      - id: sqlfluff-lint
        additional_dependencies: [dbt-duckdb, sqlfluff-templater-dbt]
```

**3. Criar a configuração do SQL.** O `.sqlfluff` diz ao conferente de SQL que o projeto usa DuckDB e dbt. Cole o código abaixo e salve com **Ctrl+S**.

```bash
# code: cria e abre o arquivo no editor.
# .sqlfluff: a configuração do sqlfluff, o conferente do SQL
code .sqlfluff
```

Conteúdo do `.sqlfluff`:

```ini
# .sqlfluff: a configuração do sqlfluff, o conferente do SQL
[sqlfluff]
# O SQL do projeto é o do DuckDB
dialect = duckdb
# Entende o {{ ref(...) }} do dbt antes de conferir
templater = dbt

[sqlfluff:templater:dbt]
# Onde ficam o dbt_project.yml e o profiles.yml: na raiz do projeto
project_dir = .
profiles_dir = .
```

**4. Ligar o pre-commit e rodar em todos os arquivos.**

```bash
# pre-commit install: liga o pre-commit, que passa a rodar em todo commit
pre-commit install
# pre-commit run --all-files: roda as conferências agora, em todos os arquivos
pre-commit run --all-files
```

Resultado esperado: na primeira vez ele instala as ferramentas (leva alguns minutos). Depois, cada conferência aparece com `Passed` ou `Failed`. O `ruff format` mostra `Failed` e `3 files reformatted`: ele não só reclamou, ele arrumou.

**5. Ver o que ele arrumou.**

```bash
# git diff: mostra o que mudou nos arquivos desde o último commit.
# Linhas com - saíram, linhas com + entraram. Para sair, aperte q
git diff
```

Resultado esperado: espaços, linhas em branco e quebras de linha arrumados em `src/ingestao.py`, `src/pipeline.py` e `tests/test_integracao.py`. A lógica não mudou: só o formato.

**6. Salvar com um commit.** Agora, todo commit passa pela conferência antes de ser salvo.

```bash
# git add -A: marca todos os arquivos novos e alterados para o commit
git add -A
# git commit: salva as mudanças. Repare que as conferências rodam sozinhas antes
git commit -m "style: padrao do codigo com pre-commit"
```

Resultado esperado: a lista de conferências aparece com `Passed` e o commit é salvo.

#### 4.3 · O pipeline confere o padrão · prática 2 de 2

O caminho deste vídeo: **acrescentar a conferência do padrão ao pipeline → enviar → verde → um colega pula o pre-commit e envia SQL fora do padrão → o pipeline fica vermelho e nada é publicado → desfazer → verde.**

**1. Acrescentar a conferência ao pipeline.** O pre-commit só roda no computador de quem instalou. O pipeline roda para todo mundo. Abra o `pipeline.yml`, apague tudo (**Ctrl+A** e **Delete**), cole a versão abaixo e salve com **Ctrl+S**. A novidade é o passo **Conferir o padrão do código**, no job `testes`.

```bash
# code: abre o arquivo do pipeline no editor
code .github/workflows/pipeline.yml
```

Conteúdo completo do `.github/workflows/pipeline.yml`:

```yaml
# Pipeline do faturamento: a cada envio de código, confere o padrão, testa,
# publica no staging e publica na produção. Uma ação só dispara tudo,
# e nada é publicado sem passar na conferência e nos testes.
name: Pipeline do faturamento

# on: o gatilho, o evento que faz o pipeline começar.
# push: toda vez que alguém envia commits para o GitHub
on:
  push:

# jobs: os conjuntos de tarefas. Três, um depois do outro:
# testes → staging → producao
jobs:
  testes:
    runs-on: ubuntu-latest           # a máquina: um Linux novo e vazio a cada execução
    env:
      DBT_PROFILES_DIR: .            # usa o profiles.yml da raiz do projeto
      DUCKDB_PATH: ci.duckdb         # um banco só dos testes, criado do zero
    # steps: os passos, na ordem em que acontecem.
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip                 # guarda os pacotes para a próxima vez ser mais rápida
      - name: Instalar as dependências (dbt, pytest...)
        run: pip install -r requirements.txt
      # Novo na Aula 4: confere o padrão do código, o mesmo do pre-commit.
      # Código fora do padrão = vermelho, e nada é publicado
      - name: Conferir o padrão do código (pre-commit)
        run: pre-commit run --all-files
      - name: Testar a regra em Python (pytest)
        run: pytest -v
      - name: Carregar os dados (a máquina começa vazia)
        run: python -m src.ingestao
      - name: Montar as tabelas e rodar os testes do dbt
        run: dbt build --target ci

  # Job 2: publica no staging, o ensaio da produção.
  # needs: só começa se o job testes passou. Teste vermelho = staging nem começa.
  staging:
    needs: testes
    runs-on: ubuntu-latest           # outra máquina nova e vazia: por isso prepara tudo de novo
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - name: Instalar as dependências
        run: pip install -r requirements.txt
      - name: Publicar no staging
        run: bash scripts/deploy.sh staging

  # Job 3: publica na produção, o que a diretoria usa.
  # needs: só começa se o staging passou. Não dá para pular o teste.
  producao:
    needs: staging
    runs-on: ubuntu-latest
    steps:
      - name: Baixar o código do repositório
        uses: actions/checkout@v7
      - name: Instalar o Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - name: Instalar as dependências
        run: pip install -r requirements.txt
      - name: Publicar na produção
        run: bash scripts/deploy.sh production
```

**2. Enviar e ver o verde.**

```bash
# git commit: salva a mudança. O -a inclui os arquivos alterados
git commit -am "ci: pipeline confere o padrao do codigo"
# git push: envia a branch para o GitHub e dispara o pipeline.
# O -u liga a branch daqui à do GitHub, para os próximos push
git push -u origin padroes/pre-commit
```

Resultado esperado: na aba **Actions**, o job **testes** mostra o passo novo, **Conferir o padrão do código (pre-commit)**, verde. Depois, **staging** e **producao** ficam verdes, em cerca de 2 minutos.

**3. Um colega envia SQL fora do padrão.** Abra o `fct_pedidos.sql` e troque o `select` (a primeira linha depois dos comentários) por `SELECT`, em maiúsculas, e salve com **Ctrl+S**. O resto do arquivo continua em minúsculas: o padrão ficou misturado.

```bash
# code: abre o modelo do faturamento no editor
code models/marts/fct_pedidos.sql
```

Agora salve sem passar pelo pre-commit, como faria alguém com pressa ou sem o pre-commit instalado:

```bash
# --no-verify: pula as conferências do pre-commit neste commit
git commit -am "feat: ajuste rapido no faturamento" --no-verify
# git push: envia para o GitHub e dispara o pipeline
git push
```

Resultado esperado: o job **testes** fica **vermelho** no passo **Conferir o padrão do código**. No log, o `sqlfluff-lint` mostra `Keywords must be consistently upper case`. O **staging** e a **producao** nem começam (*skipped*): código fora do padrão não chega na produção.

**4. Desfazer.**

```bash
# git revert: cria um commit novo que desfaz o último commit (HEAD).
# O --no-edit usa a mensagem padrão, sem abrir o editor
git revert HEAD --no-edit
# git push: envia a correção, e o pipeline roda de novo
git push
```

Resultado esperado: o pipeline fica verde de novo, até a produção.

**5. Limpar.** Volta para a branch da aula e apaga a branch de trabalho, aqui e no GitHub.

```bash
# git switch: troca para a branch da Aula 4
git switch aula-04-padroes
# git branch -D: apaga a branch de trabalho aqui no Codespace
git branch -D padroes/pre-commit
# git push origin --delete: apaga a mesma branch no GitHub
git push origin --delete padroes/pre-commit
```

#### Depois de testar · deixar tudo pronto para gravar de novo

- **No GitHub:** confira em **Branches** que a `padroes/pre-commit` foi apagada e, se quiser a aba **Actions** limpa, apague as execuções do ensaio (**…** → **Delete workflow run**).
- **No Codespace:**

```bash
# Descarta as mudanças e apaga os arquivos criados no ensaio
git reset --hard
git clean -fd
# Volta para a branch da aula
git switch aula-04-padroes
# Apaga a branch de trabalho, se ela ainda existir (se não existir, só avisa)
git branch -D padroes/pre-commit
# Desliga o pre-commit, para a gravação começar como o aluno começa
pre-commit uninstall
```

Branch desta aula: `aula-04-padroes`.

---

<a name="aula-05-lideranca"></a>

### Aula 5 · Mentoria e liderança técnica

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. A branch `aula-05-lideranca` começa com o projeto do fim da Aula 4: o pipeline confere o padrão, testa e publica. São três vídeos: 5.1 só de slides e duas práticas, 5.2 (mentoria com pair programming) e 5.3 (organizando o knowledge sharing do time).

Na reunião, só uma pessoa sabia explicar a regra do faturamento. Se ela sai de férias, o time trava. Nesta aula, o conhecimento sai da cabeça de uma pessoa e vai para o projeto: a documentação dos modelos e o passo a passo do incidente.

#### Antes de começar · entrar na branch da aula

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

#### 5.1 · O papel da liderança técnica

O vídeo 5.1 é só de slides, sem comandos.

#### 5.2 · Mentoria com pair programming · prática 1 de 2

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

#### 5.3 · Organizando o knowledge sharing do time · prática 2 de 2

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

#### Depois de testar · deixar tudo pronto para gravar de novo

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

Branch desta aula: `aula-05-lideranca`.

---

<a name="aula-06-metricas"></a>

### Aula 6 · Medindo a transformação DataOps

Roteiro da aula: copie um bloco de cada vez (botão de copiar no canto do bloco), cole no terminal do Codespace e confira o resultado. A branch `aula-06-metricas` começa com o projeto do fim da Aula 5: o pipeline, a documentação dos modelos e o runbook. São três vídeos: 6.1 só de slides e duas práticas, 6.2 (o postmortem da reunião) e 6.3 (medindo o time).

O erro da reunião foi resolvido, e o time mudou o jeito de trabalhar. Nesta aula, a história é registrada sem culpados, e a mudança vira número: quantas vezes o time publica, quanto tempo uma mudança leva para chegar à produção e quanto tempo o time leva para se recuperar de um erro.

#### Antes de começar · entrar na branch da aula

```bash
# git reset --hard: descarta as mudanças feitas nos arquivos
# e volta tudo para o último commit salvo no Git
git reset --hard
# git clean: apaga os arquivos que o Git ainda não conhece (os criados na aula).
# O -f confirma que é para apagar e o -d inclui as pastas
git clean -fd
# git switch: troca para outra branch. Aqui, a branch da Aula 6
git switch aula-06-metricas
# pre-commit install: liga o pre-commit, criado na Aula 4
pre-commit install
# Roda a ingestão: lê os CSVs da pasta data/ e grava no banco DuckDB
python -m src.ingestao
```

Resultado esperado: `1000`, `1000` e `3000` linhas carregadas.

#### 6.1 · Incidentes e métricas

O vídeo 6.1 é só de slides, sem comandos.

#### 6.2 · O postmortem da reunião · prática 1 de 2

O caminho deste vídeo: **escrever o postmortem do faturamento, sem culpados → conferir que cada causa virou um teste → enviar.**

**1. Criar uma branch de trabalho.**

```bash
# git switch -c: cria uma branch nova e já entra nela
git switch -c metricas/postmortem
```

**2. Escrever o postmortem.** O postmortem conta o que aconteceu, a causa raiz e as ações, sem apontar culpados. O comando cria a pasta e abre um arquivo novo: cole o texto abaixo e salve com **Ctrl+S**.

```bash
# mkdir -p: cria a pasta docs/postmortems
mkdir -p docs/postmortems
# code: cria e abre o arquivo do postmortem no editor
code docs/postmortems/2026-11-faturamento-divergente.md
```

Conteúdo do `docs/postmortems/2026-11-faturamento-divergente.md`:

````markdown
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
````

**3. Conferir que a causa virou teste.** Toda causa raiz vira pelo menos um teste. O teste do estorno, criado na Aula 2, continua no projeto.

```bash
# dbt build: monta as tabelas e roda todos os testes, inclusive o do estorno
dbt build
```

Resultado esperado: `valor_total_ignora_estornados` com `PASS` e, no fim, `PASS=12`. A causa raiz da reunião está coberta por teste.

**4. Enviar.**

```bash
# git add: marca o arquivo novo para o commit
git add docs/postmortems/2026-11-faturamento-divergente.md
# git commit: salva. O pre-commit confere o texto antes de salvar
git commit -m "docs: postmortem do faturamento divergente"
# git push: envia a branch para o GitHub e dispara o pipeline.
# O -u liga a branch daqui à do GitHub, para os próximos push
git push -u origin metricas/postmortem
```

Resultado esperado: o pipeline verde até a produção.

#### 6.3 · Medindo o time · prática 2 de 2

O caminho deste vídeo: **criar o script das métricas → simular um incidente (vermelho) e a recuperação (verde) → medir: deploys por semana, lead time e tempo de recuperação.**

**1. Criar o script das métricas.** O script lê as execuções do pipeline no GitHub e calcula as métricas. Cole o código abaixo e salve com **Ctrl+S**.

```bash
# code: cria e abre o script no editor
code scripts/metricas_dora.py
```

Conteúdo do `scripts/metricas_dora.py`:

```python
"""Métricas DORA do projeto, calculadas a partir das execuções do pipeline no GitHub.

Deployment frequency: quantas vezes o pipeline publicou na produção, por semana.
Lead time: quanto tempo leva do commit até a mudança estar na produção.
MTTR: quanto tempo o time leva para sair de um pipeline vermelho e voltar ao verde.
"""

import os
import re
import subprocess
from collections import Counter
from datetime import date, datetime
from statistics import median

import requests


def descobrir_repositorio() -> str:
    """Descobre o repositório sozinho: usuario/repositorio, igual ao endereço no GitHub."""
    # No Codespace, o GitHub já preenche esta variável
    if os.getenv("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    # Fora dele, lê o endereço do origin no Git
    origem = subprocess.run(
        ["git", "config", "--get", "remote.origin.url"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return re.search(r"github\.com[:/](.+?)(\.git)?$", origem).group(1)


REPO = descobrir_repositorio()
# O arquivo do pipeline criado na Aula 3
WORKFLOW = "pipeline.yml"


def buscar_execucoes() -> list[dict]:
    """Busca na API do GitHub as últimas 100 execuções do pipeline já terminadas."""
    url = f"https://api.github.com/repos/{REPO}/actions/workflows/{WORKFLOW}/runs"
    resposta = requests.get(
        url,
        headers={"Accept": "application/vnd.github+json"},
        params={"per_page": 100},
        timeout=30,
    )
    resposta.raise_for_status()
    execucoes = [
        e for e in resposta.json()["workflow_runs"] if e["status"] == "completed"
    ]
    # Da mais antiga para a mais nova, como uma linha do tempo
    return sorted(execucoes, key=lambda e: e["created_at"])


def minutos_entre(inicio: str, fim: str) -> float:
    """Diferença em minutos entre duas datas no formato da API (2026-12-02T17:19:51Z)."""
    i = datetime.fromisoformat(inicio)
    f = datetime.fromisoformat(fim)
    return (f - i).total_seconds() / 60


def deploys_por_semana(execucoes: list[dict]) -> dict[str, int]:
    """Deployment frequency: execuções verdes (que chegaram à produção), por semana."""
    por_semana = Counter()
    for e in execucoes:
        if e["conclusion"] == "success":
            ano, semana, _ = date.fromisoformat(e["created_at"][:10]).isocalendar()
            por_semana[f"{ano}, semana {semana:02d}"] += 1
    return dict(sorted(por_semana.items()))


def lead_time_minutos(execucoes: list[dict]) -> float | None:
    """Lead time: mediana do tempo entre o commit e o fim do pipeline verde."""
    tempos = [
        minutos_entre(e["head_commit"]["timestamp"], e["updated_at"])
        for e in execucoes
        if e["conclusion"] == "success"
    ]
    return median(tempos) if tempos else None


def recuperacao_minutos(execucoes: list[dict]) -> tuple[float | None, int]:
    """MTTR: mediana do tempo entre o primeiro vermelho e o próximo verde."""
    tempos = []
    vermelho_desde = None
    for e in execucoes:
        if e["conclusion"] == "failure" and vermelho_desde is None:
            vermelho_desde = e["updated_at"]  # o momento em que o time ficou sabendo
        elif e["conclusion"] == "success" and vermelho_desde is not None:
            tempos.append(minutos_entre(vermelho_desde, e["updated_at"]))
            vermelho_desde = None
    return (median(tempos) if tempos else None), len(tempos)


def formatar(minutos: float | None) -> str:
    """Mostra os minutos de um jeito fácil de ler."""
    if minutos is None:
        return "sem dados ainda"
    if minutos < 60:
        return f"{minutos:.0f} min"
    return f"{minutos / 60:.1f} h"


def main() -> None:
    execucoes = buscar_execucoes()
    verdes = sum(e["conclusion"] == "success" for e in execucoes)
    vermelhas = sum(e["conclusion"] == "failure" for e in execucoes)
    mttr, incidentes = recuperacao_minutos(execucoes)

    print(f"Repositório: {REPO}")
    print(
        f"Execuções do pipeline: {len(execucoes)} ({verdes} verdes, {vermelhas} vermelhas)"
    )
    print()
    print("Deployment frequency (deploys na produção por semana):")
    for semana, total in deploys_por_semana(execucoes).items():
        print(f"  {semana}: {total}")
    print(
        f"Lead time (mediana, do commit à produção): {formatar(lead_time_minutos(execucoes))}"
    )
    print(
        f"MTTR (mediana, do vermelho ao verde): {formatar(mttr)} em {incidentes} incidente(s)"
    )


if __name__ == "__main__":
    main()
```

**2. Enviar o script.**

```bash
# git add: marca o arquivo novo para o commit
git add scripts/metricas_dora.py
# git commit: salva. O pre-commit confere o padrão do Python
git commit -m "feat: script das metricas DORA"
# git push: envia para o GitHub e dispara o pipeline
git push
```

Resultado esperado: o pipeline verde.

**3. Simular um incidente.** A regra antiga do faturamento volta, como na Aula 3. O pipeline fica vermelho: o incidente começou.

```bash
# Copia a regra antiga da Aula 1, salva e envia
git checkout origin/aula-01-inicio -- models/marts/fct_pedidos.sql
git commit -am "test: incidente simulado, regra antiga de volta"
git push
```

Resultado esperado: na aba **Actions**, o pipeline **vermelho**. Espere ele terminar antes do próximo passo.

**4. Recuperar.** Desfaz a mudança: o pipeline volta ao verde. O tempo entre o vermelho e o verde é o tempo de recuperação.

```bash
# git revert: cria um commit que desfaz o último. O --no-edit usa a mensagem padrão
git revert HEAD --no-edit
# git push: envia a correção
git push
```

Resultado esperado: o pipeline **verde** de novo, até a produção. Espere ele terminar.

**5. Medir.**

```bash
# Roda o script: busca as execuções do pipeline no GitHub e calcula as métricas
python scripts/metricas_dora.py
```

Resultado esperado: o número de execuções (verdes e vermelhas), os deploys por semana, o lead time (alguns minutos, do commit à produção) e o MTTR, o tempo entre o vermelho e o verde. Os números dependem do que você rodou no seu repositório.

**6. Limpar.** Volta para a branch da aula e apaga a branch de trabalho, aqui e no GitHub.

```bash
# git switch: troca para a branch da Aula 6
git switch aula-06-metricas
# git branch -D: apaga a branch de trabalho aqui no Codespace
git branch -D metricas/postmortem
# git push origin --delete: apaga a mesma branch no GitHub
git push origin --delete metricas/postmortem
```

#### Depois de testar · deixar tudo pronto para gravar de novo

- **No GitHub:** confira em **Branches** que a `metricas/postmortem` foi apagada. As execuções da aba **Actions** alimentam as métricas: se quiser números da aula, não apague as execuções gravadas.
- **No Codespace:**

```bash
# Descarta as mudanças e apaga os arquivos criados no ensaio
git reset --hard
git clean -fd
# Volta para a branch da aula
git switch aula-06-metricas
# Apaga a branch de trabalho, se ela ainda existir (se não existir, só avisa)
git branch -D metricas/postmortem
```

Branch desta aula: `aula-06-metricas`.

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

## Documentação do time

- **Modelos e linhagem:** `dbt docs generate` e depois `dbt docs serve --no-browser`. No codespace, abra a porta 8080.
- **Quando um número chegar errado ou o pipeline falhar:** [docs/runbooks/incidente-de-dados.md](docs/runbooks/incidente-de-dados.md).
- **Decisões técnicas:** [docs/adr/](docs/adr/).

## Uma branch por aula

Cada branch guarda o estado do projeto **ao final** da aula. Para acompanhar uma aula, comece pela branch da aula anterior.

| Branch | Estado do projeto |
| --- | --- |
| `aula-01-inicio` | Scripts funcionando, sem testes e sem CI. O faturamento chega errado na reunião |
| `aula-02-testes` | Testes com pytest, testes de dados do dbt, cobertura e a correção do faturamento |
| `aula-03-ci-cd` | CI em todo pull request barrando a regra antiga e deploy em staging e production com aprovação |
| `aula-04-padroes` | pre-commit, template de pull request, CODEOWNERS e ADRs, incluindo a regra do faturamento |
| `aula-05-lideranca` | Documentação dos modelos e runbook de incidente de dados |
| `aula-06-metricas` | Postmortem do faturamento divergente e métricas DORA |

## Estrutura

```text
dataops-curso-historia/
├── .devcontainer/          ambiente do Codespaces
├── .github/
│   ├── workflows/          ci.yml · cd.yml
│   ├── pull_request_template.md
│   └── CODEOWNERS
├── data/                   CSVs de origem
├── src/                    ingestao.py · transformacoes.py · pipeline.py
├── tests/                  testes pytest e teste singular do dbt
├── models/                 staging/ · marts/ (dbt)
├── scripts/                faturamento.py · consultar.py · deploy.sh · metricas_dora.py
├── docs/                   adr/ · runbooks/ · postmortems/
├── .pre-commit-config.yaml
├── .sqlfluff
├── dbt_project.yml
├── profiles.yml
└── requirements.txt
```
