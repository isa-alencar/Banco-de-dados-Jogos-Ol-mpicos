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


@st.cache_data(ttl=600)
def atletas_rep_n_paises() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT a.Id, a.Nome,
        COUNT(DISTINCT r.Pais_Noc) AS Qtd_Paises,
        GROUP_CONCAT(DISTINCT r.Pais_Noc ORDER BY r.Jogos_Ano SEPARATOR ', ') AS Paises_Representados
        FROM Atleta a JOIN Representa r ON a.Id = r.Atleta_Id
        GROUP BY a.Id, a.Nome
        HAVING COUNT(DISTINCT r.Pais_Noc) > 1
        ORDER BY Qtd_Paises DESC, a.Nome ASC;
        """
    )
    return df


@st.cache_data()
def medalhista_n_esportes() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT
            Atleta.Id,
            Atleta.Nome,
            COUNT(DISTINCT Esporte_Id) AS num_esportes,
            GROUP_CONCAT(DISTINCT Esporte.Nome ORDER BY Esporte.Nome SEPARATOR ', ') AS esportes,
            GROUP_CONCAT(DISTINCT Pais_Noc ORDER BY Pais_Noc SEPARATOR ', ') AS paises
        FROM Atleta
        JOIN Compete_em ON Atleta_Id = Id
        JOIN Esporte ON Esporte.Id = Esporte_Id
        JOIN Representa ON Representa.Atleta_Id     = Compete_em.Atleta_Id
                       AND Representa.Jogos_Ano     = Compete_em.Jogos_Ano
                       AND Representa.Jogos_Estacao = Compete_em.Jogos_Estacao
        WHERE Medalha IN ('Ouro', 'Prata', 'Bronze')
          AND Atleta.Id IN (
                SELECT Atleta_Id
                FROM Compete_em
                WHERE Medalha IN ('Ouro', 'Prata', 'Bronze')
                GROUP BY Atleta_Id
                HAVING COUNT(DISTINCT Esporte_Id) > 1
          )
        GROUP BY Atleta.Id, Atleta.Nome
        ORDER BY num_esportes DESC, Atleta.Nome;
        """
    )
    return df
