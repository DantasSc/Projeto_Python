from pathlib import Path

import pandas as pd
import streamlit as st


DIRETORIO = Path(__file__).resolve().parent
LIMITE_REPOSICAO = 5
ARQUIVOS = {
    "produtos": DIRETORIO / "medicamentos.csv",
    "vendas": DIRETORIO / "vendas.csv",
}

COLUNAS = {
    "produtos": [
        "id", "nome", "principio_ativo", "categoria",
        "preco", "estoque", "controlado", "validade",
    ],
    "vendas": [
        "id", "data", "medicamento", "quantidade",
        "preco_unitario", "convenio", "receita_retida",
        "forma_pagamento", "total",
    ],
}


def carregar_csv(tipo):
    caminho = ARQUIVOS[tipo]
    colunas = COLUNAS[tipo]

    if not caminho.exists():
        return []

    try:
        df = pd.read_csv(caminho)
        if df.empty:
            return []

        for coluna in colunas:
            if coluna not in df.columns:
                df[coluna] = None

        return df[colunas].to_dict(orient="records")
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        st.warning(f"Não foi possível ler {caminho.name}.")
        return []


def salvar_csv(tipo, dados):
    caminho = ARQUIVOS[tipo]
    temporario = caminho.with_name(caminho.name + ".tmp")
    df = pd.DataFrame(dados, columns=COLUNAS[tipo])

    try:
        df.to_csv(temporario, index=False, encoding="utf-8-sig")
        temporario.replace(caminho)
    except OSError as erro:
        if temporario.exists():
            try:
                temporario.unlink()
            except OSError:
                pass
        st.error(
            f"Não foi possível salvar {caminho.name}. "
            "Feche o arquivo se ele estiver aberto em outro programa e tente novamente. "
            f"Detalhe: {erro}"
        )
        return False

    return True


def salvar_produtos(dados=None):
    if dados is None:
        dados = st.session_state.produtos
    return salvar_csv("produtos", dados)


def salvar_vendas(dados=None):
    if dados is None:
        dados = st.session_state.vendas
    return salvar_csv("vendas", dados)


def normalizar_produtos(produtos):
    for produto in produtos:
        produto["preco"] = float(produto["preco"])
        produto["estoque"] = int(produto["estoque"])
        produto["controlado"] = str(produto["controlado"]).lower() in (
            "true", "1", "sim"
        )
    return produtos


def normalizar_vendas(vendas):
    for venda in vendas:
        venda["forma_pagamento"] = venda.get("forma_pagamento") or "Não informado"
        venda["quantidade"] = int(venda["quantidade"])
        venda["preco_unitario"] = float(venda["preco_unitario"])
        venda["total"] = float(venda["total"])
        venda["convenio"] = str(venda["convenio"]).lower() in (
            "true", "1", "sim"
        )
        venda["receita_retida"] = str(venda["receita_retida"]).lower() in (
            "true", "1", "sim"
        )
    return vendas
