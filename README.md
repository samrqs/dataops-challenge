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
|   |   └── reports_generate.py
│   ├── __init__.py
│   └── main.py
|
├── tests/
|   ├── test_auth_client.py
|   ├── test_reports_check.py
│   └── test_reports_generate.py
│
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

## Testes

Os testes automatizados são implementados com Pytest.

Para executar:

```bash
python -m pytest tests/ -v
```

Os testes de autenticação utilizam mocks para simular a resposta do endpoint e validar o retorno do token.