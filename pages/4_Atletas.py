from turtle import width

import streamlit as st
from db import listar_paises, medalhista_n_esportes, atletas_rep_n_paises, idade_por_esporte, num_medalhistas_n_esportes_pais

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
    seleciona_nome = st.text_input("Pesquise o atleta por nome", placeholder="Digite o nome",).strip()

    try:
        df = atletas_rep_n_paises()
        df_filtrado = df.copy()

        if seleciona_nome:
            mascara = df_filtrado["Nome"].fillna("").str.contains(seleciona_nome, case=False)
            df_filtrado = df_filtrado[mascara]

        if df_filtrado.empty:
            st.info("Nenhum dado encontrado.")
        else:
            st.dataframe(df_filtrado, width="stretch", column_order=("Nome", "Qtd_Paises", "Noc_Paises", "Paises"), hide_index=True)
    except Exception as e:
        st.error(f"Erro ao executar atletas_rep_n_paises(): {e}")

with aba_medalhista_n_esportes:
    st.subheader("Atletas medalhistas em diferentes esportes")

    opcao_paises = listar_paises()
    seleciona_pais = st.multiselect("Selecionar país para comparar", options=opcao_paises, placeholder="Selecionar países para comparação: ")

    try:
        df = medalhista_n_esportes()
        df_filtrado = df.copy()
        df_bar = num_medalhistas_n_esportes_pais().copy()

        if seleciona_pais:
            mascara = df_filtrado["Nome_paises"].fillna("").apply(
                        lambda x: any(
                            pais in [c.strip() for c in str(x).split(",")]
                            for pais in seleciona_pais)
                        )
            df_filtrado = df_filtrado[mascara]
            df_bar = df_bar[df_bar["Nome_paises"].isin(seleciona_pais)]

        if df_filtrado.empty:
            st.info("Nenhum dado encontrado.")
        else:
            st.dataframe(df_filtrado, width="stretch", column_order=("Nome", "Qtd_esportes", "Esportes", "Nome_paises"), hide_index=True)
            st.subheader("Relação do total de atletas medalhistas em diferentes esportes por país")
            st.bar_chart(df_bar.set_index("Nome_paises")["Qtd_atletas"])
    except Exception as e:
        st.error(f"Erro ao executar medalhista_n_esportes: {e}")
