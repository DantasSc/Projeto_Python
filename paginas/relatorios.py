import pandas as pd
import streamlit as st

from persistencia import LIMITE_REPOSICAO


def render():
    st.title("Relatórios da Farmácia")
    vendas = st.session_state.vendas
    produtos = st.session_state.produtos
    faturamento = sum(venda["total"] for venda in vendas)
    totais_por_pagamento = {}
    for venda in vendas:
        forma = venda.get("forma_pagamento") or "Não informado"
        totais_por_pagamento[forma] = (
            totais_por_pagamento.get(forma, 0) + venda["total"]
        )
    vendas_controladas = [venda for venda in vendas if venda["receita_retida"]]
    estoque_baixo = [
        produto for produto in produtos
        if produto["estoque"] <= LIMITE_REPOSICAO
    ]

    col1, col2, col3 = st.columns(3)
    col1.metric("Faturamento total", f"R$ {faturamento:.2f}")
    col2.metric("Vendas registradas", len(vendas))
    col3.metric("Medicamentos controlados vendidos", len(vendas_controladas))

    st.divider()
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
    st.subheader("Medicamentos controlados vendidos")
    if vendas_controladas:
        st.dataframe(pd.DataFrame(vendas_controladas), hide_index=True, width="stretch")
    else:
        st.info("Nenhuma venda de medicamento controlado registrada.")

    st.divider()
    st.subheader("Medicamentos para reposição")
    if estoque_baixo:
        st.dataframe(
            pd.DataFrame(estoque_baixo)[["nome", "principio_ativo", "estoque"]],
            hide_index=True,
            width="stretch",
        )
    elif not produtos:
        st.error("Não há produtos no Estoque")
    else:
        st.success("Todos os medicamentos estão com estoque acima do limite.")

    st.divider()
    st.subheader("Histórico completo de vendas")
    if vendas:
        st.dataframe(pd.DataFrame(vendas), hide_index=True, width="stretch")
    else:
        st.info("Ainda não existem vendas registradas.")
