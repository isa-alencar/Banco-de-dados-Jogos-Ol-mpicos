<<<<<<< Updated upstream
=======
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

def _consultar(sql: str, params: tuple | dict | None = None) -> pd.DataFrame:
    """Executa um SELECT e devolve um Dataframe"""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        return pd.DataFrame(cursor.fetchall())
    finally:
        conn.close()


@st.cache_data
def listar_paises() -> list[str]:
    """Lista de opções para seletor (sem parâmetros -> cacheada)."""
    df = _consultar("SELECT DISTINCT Regiao FROM Pais")
    return df["Regiao"].dropna().tolist()

@st.cache_data(ttl=600)
def idade_por_esporte() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT
            e.Nome                 AS esporte,
            MIN(c.Idade)           AS idade_minima,
            ROUND(AVG(c.Idade), 1) AS idade_media,
            MAX(c.Idade)           AS idade_maxima,
            COUNT(*)               AS participacoes_com_idade
        FROM Esporte e
        JOIN Compete_em c ON c.Esporte_Id = e.Id
        WHERE c.Idade IS NOT NULL
        GROUP BY e.Id, e.Nome
        ORDER BY idade_media DESC
        """
    )
    # AVG/ROUND retornam Decimal no MySQL; converte para float para gráficos e formatação
    df["idade_media"] = df["idade_media"].astype(float)
    return df
>>>>>>> Stashed changes
