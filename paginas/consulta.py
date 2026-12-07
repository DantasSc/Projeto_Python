import pandas as pd
import streamlit as st


def render():
    st.title("Consulta de Medicamentos")
    produtos = st.session_state.produtos

    if not produtos:
        st.info("Cadastre medicamentos para começar.")
        return

    busca = st.text_input("Pesquisar por nome comercial ou princípio ativo")
    categoria_filtro = st.selectbox(
        "Filtrar por categoria",
        ["Todas"] + sorted(set(produto["categoria"] for produto in produtos)),
    )

    resultado = []
    for produto in produtos:
        corresponde_busca = (
            busca.lower() in produto["nome"].lower()
            or busca.lower() in produto["principio_ativo"].lower()
        )
        corresponde_categoria = (
            categoria_filtro == "Todas" or produto["categoria"] == categoria_filtro
        )
        if corresponde_busca and corresponde_categoria:
            resultado.append(produto)

    st.write(f"Medicamentos encontrados: {len(resultado)}")
    if resultado:
        st.dataframe(
            pd.DataFrame(resultado).drop(columns=["id"]),
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Nenhum medicamento encontrado.")
