# Dashboard de Vendas — Amazon Sale Report

Portfólio de Análise de Dados: pipeline completo simulando o dia a dia de um
Analista de Dados — extração de dados brutos, limpeza (ETL), armazenamento em
banco relacional e disponibilização via um painel web executivo.

## Arquitetura

```
CSV bruto (data/raw/)
    ↓ pandas (limpeza: duplicados, nulos, tipos, datas)
management command "import_sales" (motor/management/commands/)
    ↓ bulk_create em transação
SQLite (db.sqlite3) via Django ORM (motor/models.py)
    ↓ agregações (Sum, Avg, Count, TruncMonth)
Views Django (motor/views.py)
    ↓ JSON (json_script, sem manipulação manual de string)
Template + Chart.js (motor/templates/motor/dashboard.html)
```

## Stack

- **Python 3.13** + **pandas** para o ETL
- **Django 6.1** como orquestrador (ORM, management command, views, templates)
- **SQLite** como banco relacional
- **Chart.js** (via CDN) para os gráficos no navegador

## Dataset

`Amazon Sale Report.csv` (~129 mil linhas, dados de vendas de e-commerce da
Amazon Índia, período mar/2022–jun/2022). Baixado do Kaggle — o arquivo não
está versionado no repositório por ter 66MB; baixe o dataset e coloque em
`data/raw/Amazon Sale Report.csv` antes de rodar o ETL.

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py import_sales      # roda o ETL e carrega o banco
python manage.py runserver 8001
```

Acesse `http://localhost:8001` para ver o dashboard, ou `/admin` (após criar
um superusuário com `python manage.py createsuperuser`) para inspecionar os
dados linha a linha.

## Decisões de limpeza de dados (ETL)

- Cada linha do CSV é **um item de pedido**, não um pedido — `Order ID` se
  repete quando um pedido tem vários SKUs. Por isso o model `Sale` usa `id`
  autoincremental como chave primária e trata pedidos únicos via
  `COUNT(DISTINCT order_id)`.
- Colunas descartadas por serem ruído/sem valor analítico: `index` (índice
  original do CSV), `promotion-ids` (texto multivalorado, majoritariamente
  nulo) e `Unnamed: 22` (coluna sem nome/significado).
- `Date` (texto `MM-DD-YY`) convertido para `DateField` real.
- `Amount` convertido para `Decimal` (evita erro de arredondamento de ponto
  flutuante em valores monetários); nulo em ~6% das linhas, que coincide com
  pedidos `Cancelled` — comportamento esperado, não é dado faltando por erro.
- `ship-postal-code` (vinha como float por causa dos nulos, ex. `400081.0`)
  convertido para texto, já que CEP é identificador, não quantidade.
- 6 linhas duplicadas removidas.
- **Bug de dtype encontrado durante a validação**: o pandas 3.x usa por
  padrão um dtype `"str"` que reintroduz `float('nan')` como marcador de
  nulo mesmo depois da função de limpeza retornar `None`, o que gravava a
  string literal `"nan"` no banco em campos como `courier_status`. Corrigido
  centralizando a normalização de nulos no ponto de carga (ver
  `motor/management/commands/import_sales.py`).

## Validação com SQL puro

A pasta [`sql_queries/`](sql_queries/) tem as queries `.sql` usadas para
validar manualmente cada número do dashboard antes de confiar neles (rodadas
com `sqlite3 db.sqlite3 < sql_queries/arquivo.sql`).

## Insights gerados

- Faturamento total no período: **₹ 78.590.043,30**, em **120.378 pedidos**.
- Ticket médio: **₹ 695,30**.
- Taxa de cancelamento: **15,2%** dos pedidos.
- Faturamento cresce forte de março pra abril/2022 (pico do período) e cai
  gradualmente até junho.
- Categoria **Set** lidera o faturamento (₹ 39,2M), seguida de **kurta**
  (₹ 21,3M) — juntas respondem por mais de 75% do total.
- **Maharashtra** e **Karnataka** são os estados com maior faturamento,
  concentrando boa parte das vendas do país.
