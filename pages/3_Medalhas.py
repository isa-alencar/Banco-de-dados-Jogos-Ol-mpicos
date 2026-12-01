import streamlit as st
from db import listar_estacoes, sexo_por_edição, quadro_medalhas_pais, listar_paises_noc, linha_do_tempo_pais, medalhas_pais_por_edicao
from graficos import nome_estacao, linha_tempo, barras_tipo_medalha

st.set_page_config(page_title = "Medalhas", layout = "wide")
st.title("Medalhas")

METRICAS_LINHA = {"Medalhas":"qtd_medalhas","Atletas":"qtd_atletas"}
RENOMEAR_TIPO = {"pais": "Noc","ano":"Ano","estacao":"Estacao","ouro":"Ouro","prata":"Prata"}


def _metricas(valores):
    for coluna, (rotulo,valor) in zip(st.columns(len(valores)),valores):
        coluna.metric(rotulo,valor)
def _anos_da_estacao(estacao):
    edicoes = sexo_por_edição()[["Ano","Estacao"]].drop_duplicates()
    return edicoes[edicoes["Estacao"] == estacao]["Ano"].sort_values(ascending=False).tolist()


def render_quadro():
    st.subheader("Quadro de medalhas por país em uma edição")
    col_estacao, col_ano = st.columns(2)
    estacoes = listar_estacoes()
    estacao = col_estacao.radio("Estação",estacoes,horizontal=True, key="estacao_quadro",
        format_func=nome_estacao, index=estacoes.index("Verão") if "Verão" in estacoes else 0)
    ano = col_ano.selectbox("Ano", _anos_da_estacao(estacao), key="ano_quadro")
    df = quadro_medalhas_pais(ano, estacao)
    if df.empty:
        st.info("Nenhuma medalha encontrada para essa edição.")
        return
    _metricas([("Países medalhistas", len(df)), ("Medalhas distribuídas", int(df["Total"].sum())), ("Líder", df["Pais"].iloc[0])])
    st.dataframe(df, width="stretch", hide_index=True)
    st.caption("Medalhas de provas coletivas contam uma vez por equipe.")



def render_pais():
    st.subheader("Medalhas de um país ao longo dos anos")
    col_pais, col_metrica = st.columns(2)
    paises = listar_paises_noc()
    rotulos = dict(zip(paises["Noc"], paises["Regiao"] + " (" + paises["Noc"] + ")"))
    nocs = list(rotulos)
    noc = col_pais.selectbox("País", nocs, format_func=rotulos.get, key="pais_linha",
                             index=nocs.index("BRA") if "BRA" in nocs else 0)
    metrica = col_metrica.radio("Mostrar", list(METRICAS_LINHA), horizontal=True, key="metrica_linha")

    linha = linha_do_tempo_pais(noc)
    participou = linha[linha["qtd_atletas"] > 0]
    if participou.empty:
        st.info("Este país não tem participações registradas.")
        return
    total = int(linha["qtd_medalhas"].sum())
    melhor = linha.loc[linha["qtd_medalhas"].idxmax()]
    _metricas([("Edições disputadas", f"{len(participou)} de {len(linha)}"), ("Total de medalhas", total),
               ("Melhor edição", f"{melhor['Ano']} {nome_estacao(melhor['Estacao'])}" if total else "—")])
    st.altair_chart(linha_tempo(linha, METRICAS_LINHA[metrica], metrica), width="stretch")
    st.caption("Edições sem participação do país aparecem com 0.")

    st.markdown("**Medalhas por tipo em cada edição**")
    por_tipo = medalhas_pais_por_edicao(noc).rename(columns=RENOMEAR_TIPO)
    if por_tipo.empty:
        st.info("Este país nunca ganhou medalhas.")
        return
    st.altair_chart(barras_tipo_medalha(por_tipo), width="stretch")
    with st.expander("Ver tabela"):
        st.dataframe(por_tipo, width="stretch", hide_index=True)


ABAS = [("Quadro de medalhas", render_quadro), ("País ao longo dos anos", render_pais)]
for tab, (titulo, render) in zip(st.tabs([t for t, _ in ABAS]), ABAS):
    with tab:
        try:
            render()
        except Exception as e:
            st.error(f"Erro na aba '{titulo}': {e}")