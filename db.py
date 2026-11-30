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
        
# ======================= PÁGINA PAÍSES =======================
# Consultas 3.4.1 e 3.4.2 do relatório
 
@st.cache_data
def ranking_medalhas(tipo: str | None = None) -> pd.DataFrame:
    """Medalhas por país (Regiao), consulta 3.4.1 do relatório.
 
    `tipo` ('Ouro', 'Prata' ou 'Bronze') conta só esse tipo; None conta todas.
    """
    filtro = "WHERE c.Medalha = %s" if tipo else ""
    sql = f"""
        SELECT p.Regiao, COUNT(c.Medalha) AS num_medalhas
        FROM Pais p
        JOIN Representa r ON r.Pais_Noc = p.Noc
        JOIN Compete_em c ON c.Atleta_Id = r.Atleta_Id
                         AND c.Jogos_Ano = r.Jogos_Ano
                         AND c.Jogos_Estacao = r.Jogos_Estacao
        {filtro}
        GROUP BY p.Regiao
        ORDER BY num_medalhas DESC
    """
    conn = get_connection()
    try:
        return pd.read_sql(sql, conn, params=(tipo,) if tipo else None)
    finally:
        conn.close()
 
 
@st.cache_data
def paises_sem_medalha() -> pd.DataFrame:
    """Países que participaram e nunca ganharam medalha, consulta 3.4.2."""
    sql = """
        SELECT p.Regiao, COUNT(c.Medalha) AS qtd_medalha
        FROM Pais p
        JOIN Representa r ON r.Pais_Noc = p.Noc
        JOIN Compete_em c ON c.Atleta_Id = r.Atleta_Id
                         AND c.Jogos_Ano = r.Jogos_Ano
                         AND c.Jogos_Estacao = r.Jogos_Estacao
        GROUP BY p.Regiao
        HAVING qtd_medalha = 0
    """
    conn = get_connection()
    try:
        return pd.read_sql(sql, conn)
    finally:
        conn.close()
 
 
@st.cache_data
def continente_por_pais() -> pd.DataFrame:
    """Consulta de apoio: continente de cada Regiao (tabela Continente).
 
    Se os NOCs de uma mesma Regiao estiverem em continentes diferentes,
    o continente vem NULL (a página mostra como 'Sem classificação').
    Requer rodar continentes.sql uma vez.
    """
    sql = """
        SELECT p.Regiao,
               CASE WHEN COUNT(DISTINCT c.Nome) = 1 THEN MIN(c.Nome) END AS Continente
        FROM Pais p
        JOIN Continente c ON c.Noc = p.Noc
        GROUP BY p.Regiao
    """
    conn = get_connection()
    try:
        return pd.read_sql(sql, conn)
    finally:
        conn.close()
 
