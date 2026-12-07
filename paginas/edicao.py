from datetime import datetime

import streamlit as st

from funcoes import atualizar_tela
from persistencia import (
    carregar_csv,
    normalizar_produtos,
    salvar_produtos,
)


def render():
    if st.session_state.pop("medicamento_editado", False):
        st.success("Medicamento atualizado")
    if st.session_state.pop("medicamento_excluido", False):
        st.success("Medicamento excluído")

    st.title("Editar Medicamento")
    produtos = st.session_state.produtos
    if not produtos:
        st.info("Nenhum medicamento cadastrado.")
        return

    escolhido = st.selectbox(
        "Selecione o medicamento",
        produtos,
        format_func=lambda produto: produto["nome"],
        key="editar_selecao",
    )
    chave = str(escolhido["id"])

    with st.form(f"form_editar_{chave}"):
        nome = st.text_input(
            "Nome comercial", value=escolhido["nome"], key=f"editar_nome_{chave}"
        )
        principio = st.text_input(
            "Princípio ativo",
            value=escolhido["principio_ativo"],
            key=f"editar_principio_{chave}",
        )
        categorias = [
            "Analgésico", "Antibiótico", "Anti-inflamatório", "Antialérgico", "Outro"
        ]
        categoria = st.selectbox(
            "Categoria",
            categorias,
            index=categorias.index(escolhido["categoria"])
            if escolhido["categoria"] in categorias else 0,
            key=f"editar_categoria_{chave}",
        )
        preco = st.number_input(
            "Preço", min_value=0.0, value=float(escolhido["preco"]),
            key=f"editar_preco_{chave}",
        )
        estoque = st.number_input(
            "Estoque", min_value=0, value=int(escolhido["estoque"]),
            key=f"editar_estoque_{chave}",
        )
        controlado = st.checkbox(
            "Exige retenção de receita?",
            value=bool(escolhido["controlado"]),
            key=f"editar_controlado_{chave}",
        )
        validade_texto = st.text_input(
            "Validade (DD/MM/AAAA)",
            value=str(escolhido["validade"]),
            key=f"editar_validade_{chave}",
        )
        atualizar = st.form_submit_button("Salvar alterações")

        if atualizar:
            try:
                validade = datetime.strptime(validade_texto, "%d/%m/%Y").date()
                if not nome.strip() or not principio.strip():
                    st.error("Preencha os campos de identificação.")
                elif preco <= 0:
                    st.error("O preço deve ser maior que zero.")
                elif any(
                    produto["id"] != escolhido["id"]
                    and produto["nome"].strip().casefold() == nome.strip().casefold()
                    for produto in produtos
                ):
                    st.error("Já existe outro medicamento com esse nome.")
                else:
                    produtos_atualizados = [dict(produto) for produto in produtos]
                    produto_atualizado = next(
                        produto for produto in produtos_atualizados
                        if str(produto["id"]) == str(escolhido["id"])
                    )
                    produto_atualizado.update({
                        "nome": nome.strip(),
                        "principio_ativo": principio.strip(),
                        "categoria": categoria,
                        "preco": float(preco),
                        "estoque": int(estoque),
                        "controlado": bool(controlado),
                        "validade": validade.strftime("%d/%m/%Y"),
                    })
                    if salvar_produtos(produtos_atualizados):
                        st.session_state.produtos = normalizar_produtos(
                            carregar_csv("produtos")
                        )
                        st.session_state["medicamento_editado"] = True
                        st.rerun()
            except ValueError:
                st.error("Data inválida. Use DD/MM/AAAA.")

    st.divider()
    st.subheader("Excluir medicamento")
    st.warning(f"Esta ação removerá **{escolhido['nome']}** do cadastro.")
    with st.form(f"form_excluir_{chave}"):
        confirmar_exclusao = st.checkbox(
            f"Confirmo a exclusão de {escolhido['nome']}.",
            key=f"confirmar_exclusao_{chave}",
        )
        excluir = st.form_submit_button("Excluir medicamento")

        if excluir:
            if not confirmar_exclusao:
                st.error("Marque a confirmação antes de excluir.")
            else:
                produtos_atualizados = [
                    dict(produto) for produto in st.session_state.produtos
                    if str(produto["id"]) != str(escolhido["id"])
                ]
                if salvar_produtos(produtos_atualizados):
                    st.session_state.produtos = produtos_atualizados
                    st.session_state["medicamento_excluido"] = True
                    atualizar_tela()
