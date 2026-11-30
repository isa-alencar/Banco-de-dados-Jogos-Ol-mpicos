import streamlit as st
from db import idade_por_esporte

st.set_page_config(page_title = "Atletas", layout = "wide")
st.title("Atletas")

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