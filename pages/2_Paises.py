import altair as alt
import pandas as pd
import streamlit as st

import db

st.set_page_config(page_title="Países", page_icon="🌍", layout="wide")
st.title("🌍 Países")
st.caption("Desempenho histórico das nações nos Jogos Olímpicos (1896–2016).")

SEM_REGIAO = "Sem região cadastrada"
aba_rank, aba_sem = st.tabs(["🏅 Ranking de medalhas", "🚫 Países sem medalha"])

# ------------------------------------------------------------------ Ranking
with aba_rank:
    st.subheader("Ranking histórico de medalhas por país")

    tipo = st.radio(
        "Tipo de medalha", ["Total", "Ouro", "Prata", "Bronze"], horizontal=True
    )
    cores = {"Total": "#4C78A8", "Ouro": "#D4AF37", "Prata": "#A8A9AD", "Bronze": "#CD7F32"}

    try:
        ranking = db.ranking_medalhas(None if tipo == "Total" else tipo)
    except Exception as e:
        st.error(f"Erro ao consultar o ranking: {e}")
        st.stop()

    ranking["Regiao"] = ranking["Regiao"].fillna(SEM_REGIAO)
    ranking = ranking.rename(columns={"Regiao": "País", "num_medalhas": "Medalhas"})
    top = ranking.head(10)

    grafico = (
        alt.Chart(top)
        .mark_bar(color=cores[tipo])
        .encode(
            x=alt.X("Medalhas:Q", title=f"Medalhas ({tipo.lower()})"),
            y=alt.Y("País:N", sort="-x", title=None),
            tooltip=["País", "Medalhas"],
        )
        .properties(height=380)
    )
    st.altair_chart(grafico, width="stretch")

    with st.expander("Ver tabela completa"):
        st.dataframe(ranking, hide_index=True, width="stretch")
    st.caption(
        "A contagem é por atleta: uma medalha de esporte coletivo conta uma vez "
        "para cada integrante da equipe. Países com mais de um código NOC "
        "(ex.: Alemanha, Rússia) aparecem somados."
    )

# --------------------------------------------------------------- Sem medalha
with aba_sem:
    st.subheader("Países que participaram, mas nunca ganharam medalha")

    try:
        sem = db.paises_sem_medalha().sort_values("Regiao").reset_index(drop=True)
    except Exception as e:
        st.error(f"Erro ao consultar países sem medalha: {e}")
        st.stop()

    st.metric("Países sem nenhuma medalha", len(sem))

    try:
        apoio = db.continente_por_pais()
        sem = sem.merge(apoio, on="Regiao", how="left")
        sem["Continente"] = sem["Continente"].fillna("Sem classificação")
    except Exception:
        sem["Continente"] = None
        st.warning(
            "Tabela de continentes não encontrada. Rode `continentes.sql` no "
            "banco para habilitar o gráfico por continente."
        )

    esq, dir_ = st.columns([2, 3])

    with esq:
        if sem["Continente"].notna().all():
            cont = sem.groupby("Continente").size().reset_index(name="Países")
            cont = cont.sort_values("Países", ascending=False)
            cont["Legenda"] = cont["Continente"] + " (" + cont["Países"].astype(str) + ")"
            pizza = (
                alt.Chart(cont)
                .mark_arc()
                .encode(
                    theta="Países:Q",
                    color=alt.Color("Legenda:N", title="Continente", sort=cont["Legenda"].tolist()),
                    tooltip=["Continente", "Países"],
                )
                .properties(height=360, title="Países sem medalha por continente")
            )
            st.altair_chart(pizza, width="stretch")

    with dir_:
        busca = st.text_input("Buscar país pelo nome", placeholder="Ex.: Bhutan")
        filtrado = sem[sem["Regiao"].str.contains(busca, case=False, na=False, regex=False)] if busca else sem
        tabela = filtrado.rename(columns={"Regiao": "País", "qtd_medalha": "Medalhas"})
        if sem["Continente"].isna().all():
            tabela = tabela.drop(columns="Continente")
        st.write(f"{len(tabela)} país(es)")
        st.dataframe(tabela, hide_index=True, width="stretch")
        if "NA" in sem["Regiao"].values:
            st.caption(
                "A linha 'NA' reúne NOCs que o arquivo original deixou sem região: "
                "ROT (equipe de refugiados), TUV (Tuvalu) e UNK (desconhecido)."
            )
