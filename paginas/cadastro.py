from datetime import date
import uuid

import streamlit as st

from persistencia import salvar_produtos


def render():
    st.title("Cadastro de Medicamentos")

    with st.form("form_cadastro"):
        nome = st.text_input("Nome comercial")
        principio = st.text_input("Princípio ativo")
        categoria = st.multiselect(
            "Categoria",
            ["Analgésico", "Antibiótico", "Anti-inflamatório", "Antialérgico","Antidepressivo","Relaxante Muscular", "Outro"]
        )

        col1, col2 = st.columns(2)
        with col1:
            preco = st.number_input("Preço (R$)", min_value=0.0, step=0.50)
        with col2:
            estoque = st.number_input("Quantidade em estoque", min_value=0, step=1)

        controlado = st.checkbox("Medicamento exige retenção de receita?")
        validade = st.date_input(
            "Data de validade", value=date.today(), format="DD/MM/YYYY"
        )
        cadastrar = st.form_submit_button("Cadastrar medicamento")

        if cadastrar:
            if not nome.strip():
                st.error("Informe o nome comercial.")
            elif not principio.strip():
                st.error("Informe o princípio ativo.")
            elif preco <= 0:
                st.error("O preço deve ser maior que zero.")
            elif any(
                produto["nome"].strip().casefold() == nome.strip().casefold()
                for produto in st.session_state.produtos
            ):
                st.error("Esse medicamento já está cadastrado.")
            else:
                novo = {
                    "id": str(uuid.uuid4()),
                    "nome": nome.strip(),
                    "principio_ativo": principio.strip(),
                    "categoria": categoria,
                    "preco": float(preco),
                    "estoque": int(estoque),
                    "controlado": bool(controlado),
                    "validade": validade.strftime("%d/%m/%Y"),
                }
                produtos_atualizados = [dict(p) for p in st.session_state.produtos]
                produtos_atualizados.append(novo)
                if salvar_produtos(produtos_atualizados):
                    st.session_state.produtos = produtos_atualizados
                    st.success("Medicamento cadastrado com sucesso!")
