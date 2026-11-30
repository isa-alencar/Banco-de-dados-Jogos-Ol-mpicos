import mysql.connector
import pandas as pd
import streamlit as st


def get_connection():
    """Abre e retorna uma conexão MySQL usando .streamlit/secrets.toml."""
    cfg = st.secrets["mysql"]
    return mysql.connector.connect(
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )


@st.cache_data
def listar_paises() -> list[str]:
    """Lista de opções para seletor (sem parâmetros -> cacheada)."""
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT DISTINCT Regiao from Pais", conn)
        return df["Regiao"].dropna().tolist()
    finally:
        conn.close()
