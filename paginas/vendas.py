import streamlit as st

from funcoes import calcular_desconto, registrar_venda, atualizar_tela


def render():
    if st.session_state.pop("venda_concluida", False):
        st.success("Venda registrada e estoque atualizado")

    st.title("Caixa")
    produtos_disponiveis = [
        produto for produto in st.session_state.produtos
        if produto["estoque"] > 0
    ]

    if not produtos_disponiveis:
        st.warning("Não existem medicamentos disponíveis em estoque.")
        return

    escolha = st.selectbox(
        "Pesquisar e selecionar medicamento",
        produtos_disponiveis,
        format_func=lambda produto: f"{produto['nome']} | R$ {produto['preco']:.2f}",
        key="venda_selecao",
    )
    st.write(f"**Princípio ativo:** {escolha['principio_ativo']}")
    st.write(f"**Estoque disponível:** {escolha['estoque']}")
    st.write(f"**Preço unitário:** R$ {escolha['preco']:.2f}")

    if escolha["controlado"]:
        st.warning("Medicamento sujeito à retenção de receita.")

    chave_venda = str(escolha["id"])
    quantidade_texto = st.text_input(
        "Quantidade", value="1", key=f"venda_quantidade_{chave_venda}"
    )
    try:
        quantidade = int(quantidade_texto)
        quantidade_valida = quantidade > 0
    except (TypeError, ValueError):
        quantidade = 0
        quantidade_valida = False

    convenio = st.checkbox(
        "Cliente possui convênio ativo?", key=f"venda_convenio_{chave_venda}"
    )
    receita = False
    if escolha["controlado"]:
        receita = st.checkbox(
            "Confirmo que a receita foi apresentada e retida.",
            key=f"venda_receita_{chave_venda}",
        )

    if quantidade_valida:
        subtotal, desconto, total = calcular_desconto(
            escolha["preco"], quantidade, convenio
        )
        st.write(f"Subtotal: R$ {subtotal:.2f}")
        st.write(f"Desconto: R$ {desconto:.2f}")
        st.subheader(f"Total: R$ {total:.2f}")
    else:
        st.info("Digite uma quantidade inteira maior que zero para calcular os valores.")

    pagamento = st.selectbox(
        "Forma de Pagamento",
        [
            "Pix",
            "Dinheiro",
            "Cartão de Debito",
            "Cartão de Credito",
        ],
        key=f"venda_pagamento_{chave_venda}",
    )
    if st.button(
        "Finalizar venda",
        key=f"finalizar_venda_{chave_venda}",
        disabled=not quantidade_valida,
    ):
        sucesso, resultado = registrar_venda(
            escolha, quantidade, convenio, receita, pagamento
        )
        if sucesso:
            st.session_state["venda_concluida"] = True
            atualizar_tela()
        else:
            st.error(resultado)
