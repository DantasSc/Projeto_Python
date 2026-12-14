import pandas as pd
import streamlit as st

from persistencia import (
    LIMITE_REPOSICAO,
    carregar_csv,
    normalizar_produtos,
)


def render():
    st.title("Painel de Controle")

    # Atualiza do arquivo para evitar mostrar estoque antigo mantido na sessão.
    produtos = normalizar_produtos(carregar_csv("produtos"))
    st.session_state.produtos = produtos
    vendas = st.session_state.vendas
    total_produtos = len(produtos)
    total_unidades = sum(produto["estoque"] for produto in produtos)
    faturamento = sum(venda["total"] for venda in vendas)
    totais_por_pagamento = {}
    for venda in vendas:
        forma = venda.get("forma_pagamento") or "Não informado"
        totais_por_pagamento[forma] = (
            totais_por_pagamento.get(forma, 0) + venda["total"]
        )
    estoque_baixo = [
        produto for produto in produtos
        if produto["estoque"] <= LIMITE_REPOSICAO
    ]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Medicamentos", total_produtos)
    col2.metric("Unidades", total_unidades)
    col3.metric("Vendas", len(vendas))
    col4.metric("Faturamento", f"R$ {faturamento:.2f}")

    st.subheader("Faturamento por forma de pagamento")
    if totais_por_pagamento:
        df_pagamentos = pd.DataFrame(
            [
                {"Forma de pagamento": forma, "Total": total}
                for forma, total in totais_por_pagamento.items()
            ]
        )
        st.dataframe(df_pagamentos, hide_index=True, width="stretch")
    else:
        st.info("Ainda não existem vendas para resumir por pagamento.")

    st.divider()
    st.subheader("Alertas de Estoque")
    if estoque_baixo:
        st.error("Existem medicamentos que precisam de reposição.")
        st.dataframe(
            pd.DataFrame(estoque_baixo)[["nome", "estoque", "categoria"]],
            hide_index=True,
            width="stretch",
        )
    elif not produtos:
        st.error("Não há produtos no Estoque.")
    else:
        st.success("Nenhum medicamento com estoque baixo.")

    st.subheader("Últimas vendas")
    if vendas:
        st.dataframe(pd.DataFrame(vendas).tail(5), hide_index=True, width="stretch")
    else:
        st.info("Nenhuma venda registrada.")
