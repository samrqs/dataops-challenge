# DataOps Challenge

Projeto de Engenharia de Dados desenvolvido em Python para integração com APIs REST, autenticação OAuth 2.0, extração e transformação de dados e processamento analítico no Google BigQuery.

O pipeline realiza a extração de relatórios de uma API, transforma e armazena os dados localmente, carrega os arquivos no BigQuery e gera uma visão consolidada de planejamento versus realizado.

## Tecnologias utilizadas

- Python 3.11
- Requests
- Python-dotenv
- Pandas
- Google Cloud BigQuery
- SQL / GoogleSQL
- Pytest

## Arquitetura do projeto

```text
dataops-challenge/
│
├── data/
│   ├── raw/
│   │   └── planejado.csv
│   └── processed/
│       ├── planejado_realizado.csv
│       └── process_id.txt
│
├── sql/
│   ├── 01_split_taxonomia.sql
│   ├── 02_planejado_diario.sql
│   ├── 03_planejado_realizado.sql
│   └── 04_export_consolidado.sql
│
├── src/
│   ├── clients/
│   │   ├── __init__.py
│   │   └── auth_client.py
│   ├── reports/
│   │   ├── __init__.py
│   │   ├── reports_bigquery.py
│   │   ├── reports_check.py
│   │   ├── reports_generate.py
│   │   ├── reports_get_data.py
│   │   ├── reports_storage.py
│   │   └── reports_transform.py
│   ├── __init__.py
│   ├── config.py
│   └── main.py
│
├── tests/
│   ├── test_auth_client.py
│   ├── test_reports_check.py
│   ├── test_reports_generate.py
│   ├── test_reports_get_data.py
│   ├── test_reports_join_storage.py
│   ├── test_reports_storage.py
│   └── test_reports_transform.py
│
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.mddataops-challenge/
│
├── data/
│   ├── raw/
│   │   └── planejado.csv
│   └── processed/
│       ├── planejado_realizado.csv
│       └── process_id.txt
│
├── sql/
│   ├── 01_split_taxonomia.sql
│   ├── 02_planejado_diario.sql
│   ├── 03_planejado_realizado.sql
│   └── 04_export_consolidado.sql
│
├── src/
│   ├── clients/
│   │   ├── __init__.py
│   │   └── auth_client.py
│   ├── reports/
│   │   ├── __init__.py
│   │   ├── reports_bigquery.py
│   │   ├── reports_check.py
│   │   ├── reports_generate.py
│   │   ├── reports_get_data.py
│   │   ├── reports_storage.py
│   │   └── reports_transform.py
│   ├── __init__.py
│   ├── config.py
│   └── main.py
│
├── tests/
│   ├── test_auth_client.py
│   ├── test_reports_check.py
│   ├── test_reports_generate.py
│   ├── test_reports_get_data.py
│   ├── test_reports_join_storage.py
│   ├── test_reports_storage.py
│   └── test_reports_transform.py
│
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Configuração do ambiente

Clone o repositório:

```bash
git clone git@github.com:samrqs/dataops-challenge.git
cd dataops-challenge
```

Crie e ative um ambiente virtual:

```bash
python -m venv venv
source venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Configuração da API

Crie um arquivo `.env` na raiz do projeto:

```env
API_URL=
CLIENT_ID=
CLIENT_SECRET=
JWT_KEY=
```

As credenciais devem ser obtidas conforme a documentação da API.

**Importante:** nunca compartilhe credenciais ou envie o arquivo `.env` para o repositório.

## Configuração do Google Cloud e BigQuery

O projeto utiliza o Google BigQuery para armazenamento e processamento analítico.

### 1. Configuração do projeto GCP

Configure um projeto no Google Cloud e habilite a API BigQuery.

Projeto utilizado na implementação:

- Project ID: `dataops-challenge-2026`
- Dataset: `dataops_challenge`
- Região do dataset: `US`

O dataset precisa existir no projeto antes da execução.

### 2. Autenticação

Instale e configure o Google Cloud CLI.

Realize a autenticação das credenciais padrão de aplicação:

```bash
gcloud auth application-default login
```

Configure o projeto:

```bash
gcloud config set project dataops-challenge-2026
```

O cliente Python utiliza as Application Default Credentials para autenticar as operações no BigQuery.

A conta autenticada precisa ter permissões para carregar tabelas, consultar dados e criar ou substituir views no dataset.

### 3. Dependências do BigQuery

As dependências necessárias incluem:

- `google-cloud-bigquery`
- `pandas`
- `db-dtypes`
- `pandas-gbq`

Elas devem estar declaradas no `requirements.txt`.

## Integração com a API

### Autenticação OAuth 2.0

A autenticação utiliza o fluxo Client Credentials do OAuth 2.0.

O processo:

1. Envia as credenciais ao endpoint de autenticação.
2. Solicita um token de acesso.
3. Recebe `access_token`, `token_type` e `expires_in`.
4. Retorna os dados de autenticação para as requisições seguintes.

O token é utilizado no cabeçalho HTTP:

```http
Authorization: Bearer <access_token>
```

Implementação: `src/clients/auth_client.py`.

### Geração de relatórios

A geração é realizada pelo endpoint `generate_report`.

O período é calculado dinamicamente utilizando a data atual menos 60 dias como início e a data atual como fim.

O processo:

1. Obtém o token de acesso.
2. Calcula o período de extração.
3. Solicita a geração do relatório.
4. Recebe o identificador `process_id`.
5. Armazena o identificador em `data/processed/process_id.txt`.

Implementação: `src/reports/reports_generate.py`.

### Verificação do processamento

O endpoint `check_report` acompanha o processamento por meio do `process_id`.

- Intervalo padrão entre consultas: 10 segundos.
- Limite padrão: 30 tentativas.
- Quando `ready` é verdadeiro, o pipeline avança para a extração.
- Caso o limite seja atingido, uma exceção `TimeoutError` é lançada.

Implementação: `src/reports/reports_check.py`.

### Extração de dados

Após a conclusão do processamento, o endpoint `get_data` é utilizado para recuperar três categorias:

**Transactions**

Contém informações das transações e dados associados aos usuários.

**Products**

Contém os produtos relacionados às transações.

**Media Performance**

Contém informações de desempenho das campanhas, incluindo data, plataforma, nome da campanha, cliques, impressões e custo.

Implementação: `src/reports/reports_get_data.py`.

## Armazenamento e transformação

### Media Performance

Os dados de desempenho são armazenados em:

`data/processed/media_performance.csv`

### Transactions e Products

Os relatórios são relacionados pelo campo `transaction_id`.

A transformação consolida as informações da transação e seus respectivos produtos em uma estrutura tabular.

O resultado é armazenado em:

`data/processed/transactions_products.csv`

Entre as colunas resultantes estão:

| Coluna | Descrição |
|---|---|
| `transaction_id` | Identificador da transação |
| `date` | Data da transação |
| `user_city` | Cidade do usuário |
| `user_state` | Estado do usuário |
| `SKU` | Código do produto |
| `description` | Descrição do produto |
| `color` | Cor do produto |
| `product_price` | Preço do produto |
| `quantity` | Quantidade adquirida |

Implementações:

- `src/reports/reports_transform.py`
- `src/reports/reports_storage.py`

## Pipeline analítico no BigQuery

O processamento analítico utiliza os arquivos `planejado.csv` e `media_performance.csv`.

O arquivo de planejamento deve estar previamente disponível em `data/raw/planejado.csv`.

### Etapas do processamento

1. Carregamento dos CSVs em tabelas do BigQuery.
2. Separação da taxonomia das campanhas.
3. Expansão do planejamento para uma linha por dia.
4. Agregação das métricas realizadas.
5. Consolidação entre planejado e realizado.
6. Exportação do resultado para CSV.

### Tabelas carregadas

| Tabela | Origem |
|---|---|
| `planejado` | `data/raw/planejado.csv` |
| `media_performance` | `data/processed/media_performance.csv` |

As tabelas são atualizadas a cada execução por meio de `WRITE_TRUNCATE`.

### Views criadas

**1. `vw_media_performance`**

Separa o campo `campaign_name` nas dimensões:

- Origem
- Formato
- Objetivo
- Audiência
- Região

Também converte a data e mantém as métricas de cliques, impressões e custo.

**2. `vw_planejado_diario`**

Expande os períodos de planejamento utilizando `GENERATE_DATE_ARRAY`.

Os valores de cliques e receita planejados são distribuídos igualmente entre os dias do período, preservando o total planejado.

**3. `vw_planejado_realizado`**

Agrega as métricas realizadas por origem, formato, objetivo e data.

Em seguida, utiliza `FULL OUTER JOIN` para consolidar os dados planejados e realizados, preservando registros existentes em apenas uma das fontes.

### Queries SQL

As consultas estão separadas em arquivos na pasta `sql/`:

| Arquivo | Responsabilidade |
|---|---|
| `01_split_taxonomia.sql` | Separação da taxonomia das campanhas |
| `02_planejado_diario.sql` | Expansão diária do planejamento |
| `03_planejado_realizado.sql` | Consolidação com FULL OUTER JOIN |
| `04_export_consolidado.sql` | Consulta para exportação do resultado |

O módulo `src/reports/reports_bigquery.py` lê os arquivos SQL e executa as consultas no BigQuery.

### Limitação da receita realizada

A resposta da API `media_performance` disponibiliza os campos `date`, `platform`, `campaign_name`, `clicks`, `impressions` e `cost`.

Não existe um campo de receita realizada na resposta da API.

Por esse motivo, o pipeline mantém `cost` como custo realizado, sem tratá-lo como receita ou estimar valores não disponibilizados pela fonte.

O campo `receita_planejado` é preservado na consolidação, enquanto `custo_realizado` representa o custo informado pela API. São métricas distintas.

### Resultado final

A consolidação é exportada para:

`data/processed/planejado_realizado.csv`

O arquivo contém:

- Dimensões de origem, formato, objetivo e data.
- Cliques planejados.
- Receita planejada.
- Cliques realizados.
- Impressões realizadas.
- Custo realizado.

## Execução do pipeline completo

Com as credenciais da API e do Google Cloud configuradas, execute na raiz do projeto:

```bash
python -m src.main
```

Esse comando executa, em sequência:

1. Autenticação na API.
2. Geração do relatório.
3. Verificação do processamento.
4. Extração dos relatórios.
5. Armazenamento dos dados.
6. Cruzamento de transactions e products.
7. Carregamento dos CSVs no BigQuery.
8. Criação das views.
9. Exportação da consolidação para CSV.

## Testes automatizados

Os testes utilizam Pytest e mocks para validar as funcionalidades sem depender de chamadas reais à API.

São contemplados testes de:

- Autenticação OAuth 2.0.
- Geração de relatórios.
- Verificação do processamento.
- Extração dos dados.
- Armazenamento em CSV.
- Transformação e cruzamento de transactions e products.

Execute os testes com:

```bash
pytest -v
```