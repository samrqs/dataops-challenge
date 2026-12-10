# DataOps Challenge

Projeto de Engenharia de Dados desenvolvido em Python para integração com APIs REST, autenticação OAuth 2.0 e extração de dados.

## Tecnologias utilizadas

- Python 3.11
- Requests
- Python-dotenv
- Pytest

## Estrutura do projeto

```text
dataops_challenge/
│
├── src/
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── api_client.py
│   │   └── auth_client.py
│   |
|   ├── reports/
|   |   ├── __init__.py
|   |   ├── reports_check.py
|   |   ├── reports_generate.py
|   |   ├── reports_get_data.py
|   |   ├── reports_storage.py
|   |   └── reports_transform.py
│   ├── __init__.py
│   └── main.py
|
├── tests/
|   ├── test_auth_client.py
|   ├── test_reports_check.py
|   ├── test_reports_generate.py
|   ├── test_reports_get_data.py
│   ├── test_reports_storage.py
|   ├── test_reports_transform.py
|   └── test_reports_join_storage.py
├── .env
├── .gitignore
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

## Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
API_URL=
CLIENT_ID=
CLIENT_SECRET=
JWT_KEY=
```

As credenciais devem ser obtidas conforme a documentação da API.

**Importante:** nunca compartilhe credenciais ou envie o arquivo `.env` para o repositório.

## Autenticação OAuth 2.0

A autenticação utiliza o fluxo Client Credentials do OAuth 2.0.

O processo implementado:

1. Envio das credenciais ao endpoint de autenticação.
2. Solicitação de um token de acesso.
3. Recebimento das informações de autenticação:
   - `access_token`
   - `token_type`
   - `expires_in`
4. Retorno dos dados de autenticação para utilização nas requisições subsequentes.

O token será utilizado no cabeçalho HTTP:

```http
Authorization: Bearer <access_token>
```

A implementação está localizada em:

`src/clients/auth_client.py`

## Geração de relatórios

A geração de relatórios é realizada por meio de uma requisição
ao endpoint `generate_report`.

O processo:

1. Obtém o token OAuth 2.0.
2. Envia o período desejado para geração.
3. Recebe o identificador `process_id`.
4. Utiliza esse identificador nas próximas etapas do pipeline.

A implementação está localizada em:

`src/reports/reports_generate.py`

## Verificação do processamento

Após solicitar a geração do relatório, a API retorna um identificador único (`process_id), utilizado para acompanhar o processamento.

A verificação é realizada por meio do endpoint `check_report, enviando o identificador do processo e o token de autenticação.

O processo de verificação:

1. Envio do `process_id` e `access_token` para consultar o processamento.
2. Recebimento dos dados de status:
    - `created_at`: data e horário de criação do relatório.
    - `ready`: indicador que informa se o relatório está pronto para extração.
3. Caso `ready` seja false, o sistema aguarda o intervalo configurado e realiza uma nova consulta.
4. Caso `ready` seja true, o processamento é considerado concluído e o pipeline pode avançar para a extração dos dados.
5. Caso o limite de tentativas seja atingido, uma exceção `TimeoutError` é lançada.

A implementação possui intervalo padrão de 10 segundos entre consultas e limite de 30 tentativas, evitando consultas indefinidas à API.

A implementação está localizada em:

`src/reports/reports_check.py`

## Extração de dados

Após a conclusão do processamento (`ready = true`), o pipeline realiza a extração dos dados por meio do endpoint `get_data`.

A requisição utiliza o `process_id` retornado durante a geração do relatório, o token de autenticação e o tipo de relatório desejado.

### Tipos de relatórios

A extração contempla três categorias:

**1. Transactions**

Retorna um objeto JSON em que cada chave representa um `transaction_id`, contendo a data da transação e os dados associados ao usuário (`user_data`).

**2. Products**

Retorna uma lista de objetos associados às transações. Cada transação pode conter múltiplos produtos.

**3. Media Performance**

Retorna uma lista de registros com informações de desempenho das campanhas de mídia.

### Processo de extração

1. Verificação da disponibilidade do relatório por meio do endpoint `check_report`.
2. Aguardo até que o processamento seja concluído (`ready = true`).
3. Solicitação dos dados de cada categoria utilizando o endpoint `get_data`.
4. Organização dos resultados por tipo de relatório.

A implementação está localizada em:

`src/reports/reports_get_data.py`

## Armazenamento dos relatórios

Após a extração, os dados são armazenados de acordo com sua finalidade:

- `media_performance`: armazenado em formato CSV na camada de dados processados.
- `transactions` e `products`: utilizados na etapa de transformação e cruzamento dos dados.

### Estrutura de armazenamento

```text
data/
└── processed/
    └── media_performance.csv
```

A implementação está localizada em:

`src/reports/reports_storage.py`

O diretório de destino é criado automaticamente caso não exista. Os arquivos são armazenados em UTF-8 e sobrescritos a cada execução.

## Transformação e cruzamento dos dados

Os relatórios `transactions` e `products` são relacionados por meio do campo `transaction_id`.

A transformação consolida as informações das transações e dos respectivos produtos em uma estrutura tabular.

### Colunas do resultado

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

Quando uma transação possui múltiplos produtos, cada produto é representado em uma linha, mantendo as informações correspondentes à transação.

### Armazenamento do resultado

O resultado consolidado é salvo em formato CSV:

`data/processed/transactions_products.csv`

### Implementação

- `src/reports/reports_transform.py`: responsável pelo cruzamento e organização dos dados.
- `src/reports/reports_storage.py`: responsável pelo armazenamento dos arquivos.

## Testes

Os testes automatizados utilizam Pytest e mocks para validar as funcionalidades do projeto sem depender de chamadas reais à API.

São contemplados testes de:

- Autenticação OAuth 2.0.
- Geração de relatórios.
- Verificação do processamento.
- Extração dos dados.
- Armazenamento dos relatórios em CSV.
- Transformação e cruzamento dos relatórios `transactions` e `products`.
- Validação dos arquivos gerados.

Para executar todos os testes:

```bash
python -m pytest -v
```