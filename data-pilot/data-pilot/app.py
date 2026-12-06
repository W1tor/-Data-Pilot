"""Camada 3 - Painel e chat (Streamlit). Rode com: streamlit run app.py"""
import plotly.express as px
import streamlit as st

from src import metrics
from src.chat import ask
from src.data_prep import CLEAN_PATH, RAW_PATH, load_clean, prepare

st.set_page_config(page_title="Data Pilot", page_icon="✈️", layout="wide")


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def get_data():
    if not CLEAN_PATH.exists():
        if not RAW_PATH.exists():
            st.error("Coloque o arquivo data/sales.csv no projeto.")
            st.stop()
        prepare()
    return load_clean()


df = get_data()

st.sidebar.title("✈️ Data Pilot")
menu = st.sidebar.radio("Menu", ["📊 Painel", "💬 Conversa com os dados"])

# ---------------------------------------------------------------- Painel
if menu == "📊 Painel":
    st.title("📊 Painel de vendas")
    escolha = st.selectbox("Categoria", ["Todas"] + metrics.listar_categorias(df))
    cat = None if escolha == "Todas" else escolha

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Receita total", brl(metrics.receita_total(df, cat)))
    c2.metric("Pedidos", metrics.total_pedidos(df, cat))
    c3.metric("Ticket médio", brl(metrics.ticket_medio(df, cat)))
    c4.metric("Clientes únicos", metrics.clientes_unicos(df, cat))
    c5.metric("Receita média/cliente", brl(metrics.receita_media_por_cliente(df, cat)))

    mensal = metrics.receita_por_mes(df, cat)
    fig = px.bar(mensal, x="mes", y="receita", title="Receita por mês",
                 labels={"mes": "Mês", "receita": "Receita (R$)"})
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------------ Chat
else:
    st.title("💬 Converse com os dados")
    st.caption("O Python calcula, a IA só explica.")

    if "chat" not in st.session_state:
        st.session_state.chat = []

    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if pergunta := st.chat_input("Ex.: Qual foi a receita total?"):
        with st.chat_message("user"):
            st.markdown(pergunta)
        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                try:
                    resposta, tools_usadas = ask(pergunta, df, st.session_state.chat)
                except Exception as e:  # modelo gratuito falha às vezes
                    resposta, tools_usadas = f"⚠️ Não foi possível responder agora: {e}", []
            st.markdown(resposta)
            if tools_usadas:
                st.caption("🛠️ Ferramentas usadas: " + ", ".join(tools_usadas))
        st.session_state.chat += [
            {"role": "user", "content": pergunta},
            {"role": "assistant", "content": resposta},
        ]
