import streamlit as st
from db import get_connection, listar_paises

st.set_page_config(page_title="Teste de Conexão MySQL")
st.title("Teste de conexão com o banco")

if st.button("Testar conexão"):
    try:
        conn = get_connection()
        conectado = conn.is_connected()
        conn.close()
        if conectado:
            st.success("Conexão com o MySQL estabelecida com sucesso!")
        else:
            st.warning("Conexão criada, mas is_connected() retornou False.")
    except Exception as e:
        st.error(f"Falha ao conectar: {e}")

st.divider()
st.subheader("Teste da consulta cacheada (listar_paises)")

try:
    paises = listar_paises()
    st.write(f"Total de países retornados: {len(paises)}")
    st.selectbox("Selecione um país:", paises)
except Exception as e:
    st.error(f"Erro ao executar listar_paises(): {e}")
