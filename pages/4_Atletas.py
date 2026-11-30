from turtle import width

import streamlit as st
from db import medalhista_n_esportes, atletas_rep_n_paises, idade_por_esporte

st.set_page_config(page_title = "Atletas", layout = "wide")
st.title("Atletas")

aba_idade_por_esporte, aba_atletas_rep_n_paises, aba_medalhista_n_esportes = st.tabs(["Idade dos participantes por esporte", "Atletas que representaram mais de um país", "Atletas com medalhas em diferentes esportes"])

with aba_idade_por_esporte:
    st.subheader("Idade dos participantes por esporte")

    try:
        df = idade_por_esporte()

        if df.empty:
            st.info("Nenhum dado encontrado.")
        else:
            st.dataframe(df, width="stretch", hide_index=True)
            st.bar_chart(df.set_index("esporte")["idade_minima"])
    except Exception as e:
        st.error(f"Erro ao executar idade_por_espor(): {e}")


with aba_atletas_rep_n_paises:
    st.subheader("Atletas representantes de diferentes países")

    try:
        df = atletas_rep_n_paises()

        if df.empty:
            st.info("Nenhum dado encontrado.")
        else:
            st.dataframe(df, width="stretch", column_order=("Nome", "Qtd_Paises", "Paises_Representados"), hide_index=True)
    except Exception as e:
        st.error(f"Erro ao executar atletas_rep_n_paises(): {e}")

with aba_medalhista_n_esportes:
    st.subheader("Atletas representantes de diferentes países")

    try:
        df = medalhista_n_esportes()

        if df.empty:
            st.info("Nenhum dado encontrado.")
        else:
            st.dataframe(df, width="stretch", column_order=("Nome", "num_esportes", "esportes", "paises"), hide_index=True)
    except Exception as e:
        st.error(f"Erro ao executar medalhista_n_esportes: {e}")
