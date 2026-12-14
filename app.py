import streamlit as st

from paginas import (
    cadastro,
    consulta,
    edicao,
    painel,
    relatorios,
    vendas,
)
from persistencia import carregar_csv, normalizar_produtos, normalizar_vendas


st.set_page_config(page_title="DS Pharma", layout="wide")


if "produtos" not in st.session_state:
    st.session_state.produtos = normalizar_produtos(carregar_csv("produtos"))

if "vendas" not in st.session_state:
    st.session_state.vendas = normalizar_vendas(carregar_csv("vendas"))


st.sidebar.image("assets/logo-ds-pharma.png", width=230)
st.sidebar.title("DS Pharma")
pagina = st.sidebar.selectbox(
    "Navegação",
    [
        "Realizar Venda",
        "Consultar Medicamentos",
        "Cadastrar Medicamento",
        "Editar Medicamento",
        "Painel de Controle",
        "Relatórios",
    ],
)

st.sidebar.divider()
st.sidebar.caption(
    "Sistema desenvolvido por:\n\n"
    "Dantas Emanoel\n\n"
    "Maria Clara\n\n"
    "Vivian Maria\n\n"
    "Carlos Miguel"
)


paginas = {
    "Realizar Venda": vendas.render,
    "Consultar Medicamentos": consulta.render,
    "Cadastrar Medicamento": cadastro.render,
    "Editar Medicamento": edicao.render,
    "Painel de Controle": painel.render,
    "Relatórios": relatorios.render,
}

paginas[pagina]()
