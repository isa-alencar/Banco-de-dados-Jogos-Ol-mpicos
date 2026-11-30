import streamlit as st

from db import atletas_por_estacao,estatisticas_idade_por_esporte, historico_atleta, listar_estacoes
from graficos import barras_medalhas, boxplot_idade, dispersao, nome_estacao

st.set_page_config(page_title="Atletas", layout="wide")
st.title("Atletas")

LIMITE_DROPDOWN = 200
ROTULOS_METRICAS = {
    "Edicoes": "Edições", "Ouro": "Ouro", "Prata": "Prata",
    "Bronze": "Bronze", "Total": "Total",
}
METRICAS = list(ROTULOS_METRICAS)


# ---------- Dados da dispersão ----------
def _jitter(ids, salt):
    # pseudo-aleatório por Id: o ponto de um atleta não muda ao trocar o filtro
    return (((ids * 2654435761 + salt) % 1000) / 1000 - 0.5) * 0.4


@st.cache_data
def _dados_dispersao(estacoes: tuple):
    base = atletas_por_estacao()
    df = base[base["Estacao"].isin(estacoes)]
    df = df.groupby(["Id", "Nome"], as_index=False)[METRICAS].sum()
    df["Edicoes_j"] = (df["Edicoes"] + _jitter(df["Id"], 1)).round(2)
    df["Total_j"] = (df["Total"] + _jitter(df["Id"], 7)).round(2)
    return df


# ---------- Callbacks de seleção ----------
def _ao_clicar_no_grafico():
    sel = st.session_state["grafico_atletas"].selection.get("ponto", [])
    if sel:
        st.session_state["atleta_id"] = int(sel[0]["Id"])
        st.session_state.pop("dropdown_atleta", None)


def _ao_escolher_no_dropdown():
    escolhido = st.session_state.get("dropdown_atleta")
    if escolhido is not None:
        st.session_state["atleta_id"] = int(escolhido)


# ---------- Componentes ----------
def _filtro_estacao(key: str) -> tuple:
    estacoes = listar_estacoes()
    escolha = st.radio(
        "Edições", ["Todas", *estacoes], horizontal=True, key=key,
        format_func=lambda v: v if v == "Todas" else nome_estacao(v),
    )
    return tuple(estacoes) if escolha == "Todas" else (escolha,)


def _busca_por_nome(dados):
    nome = st.text_input("Buscar atleta pelo nome")
    if not nome:
        return
    achados = dados[dados["Nome"].str.contains(nome, case=False, regex=False, na=False)]
    if achados.empty:
        st.info("Nenhum atleta encontrado.")
        return

    rotulos = {
        int(r.Id): f"{r.Nome} — {r.Edicoes} edição(ões), {r.Total} medalha(s) (id {r.Id})"
        for r in achados.head(LIMITE_DROPDOWN).itertuples()
    }
    st.selectbox(
        f"Atletas encontrados ({len(achados)})",
        options=list(rotulos),
        format_func=rotulos.get,
        index=None,
        placeholder="Escolha um atleta",
        key="dropdown_atleta",
        on_change=_ao_escolher_no_dropdown,
    )
    if len(achados) > LIMITE_DROPDOWN:
        st.caption(f"Mostrando os {LIMITE_DROPDOWN} primeiros. Refine a busca para ver os demais.")


def _painel_atleta(base, atleta_id: int):
    linhas = base[base["Id"] == atleta_id]  # todas as estações
    if linhas.empty:
        st.warning("Atleta não encontrado.")
        return

    st.subheader(linhas["Nome"].iloc[0])
    totais = linhas[METRICAS].sum()
    for coluna, (campo, rotulo) in zip(st.columns(len(ROTULOS_METRICAS)), ROTULOS_METRICAS.items()):
        coluna.metric(rotulo, int(totais[campo]))

    hist = historico_atleta(atleta_id)
    if hist.empty:
        st.info("Atleta sem participações nos jogos.")
        return

    st.markdown("**Medalhas**")
    medalhas = hist[hist["Medalha"].notna()]
    if medalhas.empty:
        st.info("Este atleta não ganhou medalhas.")
    else:
        st.altair_chart(barras_medalhas(medalhas), width="stretch")

    st.markdown("**Histórico completo**")
    st.dataframe(hist, width="stretch", hide_index=True)


# ---------- Abas ----------
def aba_idade():
    estacoes = _filtro_estacao("filtro_estacao_idade")
    stats = estatisticas_idade_por_esporte(estacoes)
    if stats.empty:
        st.info("Nenhum dado encontrado para o filtro selecionado.")
        return

    escolhidos = st.multiselect(
        "Comparar esportes",
        options=sorted(stats["Esporte"].unique()),
        placeholder="Todos os esportes (selecione para filtrar e comparar)",
        key="comparar_esportes_idade",
    )
    dados = stats[stats["Esporte"].isin(escolhidos)] if escolhidos else stats

    st.altair_chart(boxplot_idade(dados), width="stretch")
    st.caption("Linha cinza: mínimo a máximo. Caixa: Q1 a Q3. Traço branco: mediana.")
    with st.expander("Ver tabela"):
        st.dataframe(dados, width="stretch", hide_index=True)


def aba_busca():
    base = atletas_por_estacao()
    if base.empty:
        st.info("Nenhum atleta encontrado no banco.")
        return

    estacoes = _filtro_estacao("filtro_estacao_busca")
    dados = _dados_dispersao(estacoes)
    if dados.empty:
        st.info("Nenhum atleta nesse filtro.")
        return

    _busca_por_nome(dados)

    atleta_id = st.session_state.get("atleta_id")
    st.altair_chart(
        dispersao(dados, atleta_id),
        width="stretch",
        on_select=_ao_clicar_no_grafico,
        key="grafico_atletas",
    )
    st.caption("Cada ponto é um atleta. Clique em um ponto ou use a busca para selecionar.")

    if atleta_id is None:
        st.info("Escolha um atleta no dropdown ou clique em um ponto do gráfico.")
        return
    if not dados["Id"].eq(atleta_id).any():
        st.caption("O atleta selecionado não participou das edições do filtro.")
    _painel_atleta(base, atleta_id)


# ---------- Página ----------
tab_idade, tab_busca = st.tabs(["Idade por esporte", "Buscar atleta"])
for tab, renderizar in ((tab_idade, aba_idade), (tab_busca, aba_busca)):
    with tab:
        try:
            renderizar()
        except Exception as e:
            st.error(f"Erro ao carregar a aba: {e}")