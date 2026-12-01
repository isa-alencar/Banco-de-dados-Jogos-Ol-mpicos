import streamlit as st
import altair as alt
from db import edicoes_com_mais_participantes
from db import sexo_por_edição
from db import cidades_sede
from db import media_participantes_estacao

st.set_page_config(page_title = "Edições", layout = "wide")

st.title("Edições")

st.session_state.setdefault("estacao", True)
estacao = st.toggle("☀️Verão" if st.session_state.estacao else "❄️Inverno", key="estacao")
estacaoValue =  "Verão" if estacao else "Inverno"
tab1, tab2, tab3 = st.tabs(["Cidades sede", "Edições com mais participantes que a média", "Distribuição de genêro por edição"])

with tab1:
    st.subheader("Cidades sede")

    try:
        df = cidades_sede()

        if df.empty:
            st.info("Nenhum dado encontrado.")
        else:
            busca = st.text_input("", placeholder="Digite o ano ou a cidade")
            if busca:
                mask = df.apply(lambda row: row.astype(str).str.contains(busca, case=False, na=False).any(), axis=1)
                df = df[mask]
            df_estacao = df[df["jogos_estacao"] == estacaoValue]
            st.dataframe(df_estacao,hide_index = True, column_order=('jogos_ano',"nome"))
    except Exception as e:
        st.error(f"Erro ao executar edicoes_com_mais_participantes(): {e}")


with tab2:
    st.subheader("Edições com mais participantes que a média")

    try:
        df = edicoes_com_mais_participantes()
        media = media_participantes_estacao()

        if df.empty:
            st.info("Nenhum dado encontrado.")
        else:
            # st.dataframe(df, width="stretch", hide_index=True)
            df_estacao = df[df["Jogos_Estacao"] == estacaoValue]
            media_estacao= float(media[media["Jogos_Estacao"] == estacaoValue]["media_estacao"].values[0])
            st.metric("Média de atletas na estação", f"{media_estacao:,.0f}".replace(",", "."))
            barras = (
                alt.Chart(df_estacao)
                .mark_bar(color= 'orange' if estacao else 'cyan')
                .encode(
                    x=alt.X("Jogos_Ano:O", title="Ano"),
                    y=alt.Y("qtd_atletas:Q", title="Atletas"),
                )
            )
            linha = alt.Chart(df_estacao).mark_rule(color='red').encode(
                y= alt.datum(media_estacao)
            )
            st.altair_chart(barras + linha)
            
    except Exception as e:
        st.error(f"Erro ao executar edicoes_com_mais_participantes(): {e}")

with tab3:
    st.subheader("Distribuição de genêro por edição")

    try:
        df = sexo_por_edição()
        if df.empty:
            st.info("Nenhum dado encontrado.")
        else:
            #st.dataframe(df, width="stretch", hide_index=True)
            df_estacao = df[df["Estacao"] == estacaoValue]
            linha_do_tempo = (
                alt.Chart(df_estacao)
                .mark_bar()
                .encode(
                    x = "Ano:O",
                    y = alt.X("sum(Total_Atletas)", title="Porcentagem").stack("normalize"),
                    color = alt.Color(
                        "Sexo:N",
                        scale=alt.Scale(
                            range=["Pink", "Blue"],   # rosa, azul
                        ),
                    )
                )
            )
            st.altair_chart(linha_do_tempo)
    except Exception as e:
        st.error(f"Erro ao executar sexo_por_edição(): {e}")