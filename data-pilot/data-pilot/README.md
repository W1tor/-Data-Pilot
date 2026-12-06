<div align="center">

# ✈️ Data Pilot

**Um painel de vendas em Python que também conversa.**
Você pergunta em português, e um agente de IA responde com as métricas que o seu código calculou.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![OpenRouter](https://img.shields.io/badge/OpenRouter-modelo%20gratuito-6467F2)

</div>

---

## 💡 A regra que segura tudo

> **O Python calcula, a IA só explica.**

O modelo de linguagem **não faz conta e não inventa número**. Ele apenas escolhe qual função chamar (*tool calling*); quem calcula é o pandas. Por isso, até um modelo gratuito entrega respostas confiáveis, e os números do chat sempre batem com os do painel.

---

## 📸 Demonstração

| Painel | Chat com os dados |
|:---:|:---:|
| ![Painel](docs/painel.png) | ![Chat](docs/chat.png) |

---

## ✨ Funcionalidades

### 📊 Menu 1 · Painel
- Cards com **receita total**, **pedidos**, **ticket médio** e **clientes únicos**
- Gráfico de **receita por mês** (Plotly)
- **Filtro por categoria**

### 💬 Menu 2 · Conversa com os dados
- Perguntas em linguagem natural, em português
- O modelo **escolhe sozinho** a função certa, o Python executa e a IA explica o resultado

---

## 🧱 Como funciona

```mermaid
flowchart LR
    A[(sales.csv)] --> B[Limpeza<br/>pandas]
    B --> C[(sales_clean.csv)]
    C --> D[Métricas<br/>funções Python]
    D --> E[Painel<br/>Streamlit + Plotly]
    D --> F[Ferramentas<br/>tool calling]
    G[Pergunta em PT-BR] --> H{{Modelo<br/>OpenRouter}}
    H -- escolhe a ferramenta --> F
    F -- resultado calculado --> H
    H --> I[Resposta em PT-BR]
```

O app é construído em **camadas, sem framework de agentes**:

1. **Dado:** leitura, limpeza e criação da coluna de receita
2. **Métricas:** uma função por pergunta de negócio
3. **Painel:** cards, filtro e gráfico
4. **Chat:** ligação com o modelo via OpenRouter
5. **Ferramentas:** o modelo pede a função pelo nome e o código executa

---

## 🗂️ Estrutura do projeto

```text
data-pilot/
├── data/
│   ├── sales.csv            # dado bruto
│   └── sales_clean.csv      # dado limpo (separador ; e decimal ,)
├── src/
│   ├── data_prep.py         # limpeza e preparação
│   ├── metrics.py           # funções de métricas
│   ├── tools.py             # descrição das ferramentas + executor
│   └── chat.py              # integração com o OpenRouter
├── scripts/
│   └── generate_sample_data.py  # gera um sales.csv de exemplo
├── docs/
│   ├── painel.png           # print do painel
│   └── chat.png             # print da conversa
├── app.py                   # aplicação Streamlit
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 📦 Origem e tratamento dos dados

Os dados vêm de uma **planilha de vendas de uma loja** (`data/sales.csv`). Este repositório inclui um conjunto de **dados fictícios de exemplo**, gerado por `scripts/generate_sample_data.py`, para que o app rode logo após o clone. Basta substituir o arquivo pelo seu. A preparação, feita com pandas, inclui:

- ✅ Conversão de datas
- ✅ Padronização do `status`
- ✅ Remoção de duplicados
- ✅ Criação da coluna de **receita**
- ✅ Gravação do arquivo limpo com `;` como separador e vírgula como decimal (e leitura do mesmo jeito)

---

## 🚀 Como rodar

### 1. Clone o repositório

```bash
git clone https://github.com/W1tor/data-pilot.git
cd data-pilot
```

### 2. Crie o ambiente virtual e instale as dependências

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate
# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure o `.env`

Crie uma conta no [OpenRouter](https://openrouter.ai), gere uma chave de API e copie o arquivo de exemplo:

```bash
cp .env.example .env
```

Edite o `.env`:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

> 🔒 O `.env` está no `.gitignore`. Apenas o `.env.example` é versionado.

### 4. Execute o app

```bash
streamlit run app.py
```

> Use `streamlit run`, e **não** `python app.py`.

---

## 🛠️ Ferramentas que o modelo pode chamar

Todas consideram **apenas pedidos concluídos**.

| Ferramenta | O que responde | Parâmetros |
|---|---|---|
| `receita_total` | Quanto foi vendido no total | `categoria` (opcional) |
| `total_pedidos` | Quantidade de pedidos | `categoria` (opcional) |
| `ticket_medio` | Receita média por pedido | `categoria` (opcional) |
| `clientes_unicos` | Número de clientes distintos | `categoria` (opcional) |
| `taxa_cancelamento` | Percentual de pedidos cancelados | `categoria` (opcional) |
| `receita_media_por_cliente` ⭐ | Receita média por cliente | `categoria` (opcional) |

### Como a escolha acontece

```text
Pergunta  ──►  Modelo lê nome + descrição + parâmetros de cada ferramenta
          ──►  Pede a ferramenta pelo nome
          ──►  Python executa e devolve o número
          ──►  Modelo explica em português
```

A **descrição** de cada ferramenta é o que guia a escolha do modelo. Descrições claras e distintas entre si aumentam a chance de ele acertar.

---

## ⭐ Melhoria escolhida

**Nova métrica: receita média por cliente.**

- Calculada em `src/metrics.py`
- Exposta como ferramenta no chat (`receita_media_por_cliente`)
- Exibida como card no painel
- Validada: o valor do chat é idêntico ao do painel

<details>
<summary>💬 Exemplos de perguntas</summary>

- "Qual foi a receita total?"
- "Quantos pedidos tivemos na categoria Eletrônicos?"
- "Qual o ticket médio?"
- "Quantos clientes únicos compraram?"
- "Qual a taxa de cancelamento?"
- "Qual a receita média por cliente?"

</details>

<details>
<summary>🔭 Ideias para evoluir</summary>

- Gráfico novo: as 5 cidades que mais vendem
- Ferramenta com filtro de período (datas de início e fim)
- Mais métricas por categoria ou por cliente

</details>

---

## ⚠️ Limitações conhecidas

- O modelo gratuito tem **limite de uso** e **velocidade variável**, então uma resposta pode falhar de vez em quando. Tente novamente.
- Se trocar de modelo, confira no OpenRouter se ele **suporta chamada de ferramentas**.

---

## ✅ Checklist de entrega

- [x] `.env` no `.gitignore`; só o `.env.example` versionado
- [x] Números do chat batem com os do painel
- [x] Todo arquivo e pasta citados no README existem e têm conteúdo
- [x] Prints do painel e do chat em `docs/`
- [x] Repositório público, na minha conta, com nome em minúsculas e sem acento

---

## 📚 Aprendizados

- Separar **cálculo** (código) de **explicação** (IA) evita alucinação de números
- Boas descrições de ferramenta definem a qualidade da escolha do modelo
- Um app em camadas é fácil de testar, evoluir e reaproveitar em qualquer outra base

---

<div align="center">

Feito com 💙 como projeto prático de **Python, Streamlit e IA com ferramentas**.

</div>
