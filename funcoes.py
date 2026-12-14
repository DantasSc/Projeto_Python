from datetime import datetime
import uuid

import streamlit as st

from persistencia import salvar_produtos, salvar_vendas


def calcular_desconto(preco, quantidade, convenio):
    subtotal = preco * quantidade
    desconto = subtotal * 0.15 if convenio else 0
    total = subtotal - desconto
    return subtotal, desconto, total


def registrar_venda(produto, quantidade, convenio, receita, pagamento):
    if quantidade <= 0:
        return False, "Quantidade inválida."

    if quantidade > produto["estoque"]:
        return (
            False,
            f"Estoque insuficiente: há {produto['estoque']} unidade(s) disponível(is), "
            f"mas foram solicitadas {quantidade}.",
        )

    if produto["controlado"] and not receita:
        return False, "É necessário confirmar a retenção da receita."

    _, _, total = calcular_desconto(produto["preco"], quantidade, convenio)
    venda = {
        "id": str(uuid.uuid4()),
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "medicamento": produto["nome"],
        "quantidade": int(quantidade),
        "preco_unitario": float(produto["preco"]),
        "convenio": bool(convenio),
        "receita_retida": bool(receita),
        "forma_pagamento": pagamento,
        "total": round(total, 2),
    }

    produtos_anteriores = [dict(item) for item in st.session_state.produtos]
    produtos_atualizados = [dict(item) for item in st.session_state.produtos]
    produto_atualizado = next(
        item for item in produtos_atualizados
        if str(item["id"]) == str(produto["id"])
    )
    produto_atualizado["estoque"] = int(produto_atualizado["estoque"]) - int(quantidade)
    vendas_atualizadas = [dict(item) for item in st.session_state.vendas] + [venda]

    if not salvar_produtos(produtos_atualizados):
        return False, "Não foi possível atualizar o estoque. A venda não foi concluída."

    if not salvar_vendas(vendas_atualizadas):
        # Restaura o estoque caso não seja possível registrar a venda.
        salvar_produtos(produtos_anteriores)
        return False, "Não foi possível registrar a venda. O estoque foi restaurado."

    st.session_state.produtos = produtos_atualizados
    st.session_state.vendas = vendas_atualizadas
    return True, total


def atualizar_tela():
    rerun = getattr(st, "rerun", None)
    rerun()
