from ast import literal_eval

import pandas as pd
import streamlit as st


def _categorias_do(produto):
    """Retorna categorias como lista, tanto da sessão quanto do CSV."""
    categorias = produto.get("categoria", [])
    if isinstance(categorias, str):
        try:
            categorias = literal_eval(categorias)
        except (ValueError, SyntaxError):
            pass
    if isinstance(categorias, (list, tuple, set)):
        return [str(categoria) for categoria in categorias if categoria]
    return [str(categorias)] if categorias else []


def render():
    st.title("Consulta de Medicamentos")
    produtos = st.session_state.produtos

    if not produtos:
        st.info("Cadastre medicamentos para começar.")
        return

    busca = st.text_input("Pesquisar por nome comercial ou princípio ativo")
    categoria_filtro = st.selectbox(
        "Filtrar por categoria",
        ["Todas"] + sorted({
            categoria
            for produto in produtos
            for categoria in _categorias_do(produto)
        }),
    )

    resultado = []
    for produto in produtos:
        corresponde_busca = (
            busca.lower() in produto["nome"].lower()
            or busca.lower() in produto["principio_ativo"].lower()
        )
        corresponde_categoria = (
            categoria_filtro == "Todas"
            or categoria_filtro in _categorias_do(produto)
        )
        if corresponde_busca and corresponde_categoria:
            resultado.append(produto)

    st.write(f"Medicamentos encontrados: {len(resultado)}")
    if resultado:
        tabela = pd.DataFrame(resultado).drop(columns=["id"])
        tabela["categoria"] = [
            ", ".join(_categorias_do(produto)) for produto in resultado
        ]
        st.dataframe(
            tabela,
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Nenhum medicamento encontrado.")
