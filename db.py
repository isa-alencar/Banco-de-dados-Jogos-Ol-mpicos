import mysql.connector
import pandas as pd
import streamlit as st

CONTAGENS = ["Edicoes", "Ouro", "Prata", "Bronze", "Total"]

# ---------- Func Auxiliares ----------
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
        cursor = conn.cursor()
        cursor.execute(sql, params)
        return pd.DataFrame(cursor.fetchall(),columns = cursor.column_names)
    finally:
        conn.close()

def _inteiros(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    """SUM/COUNT voltam como Decimal no MySQL; converte para int."""
    df[colunas] = df[colunas].astype(int)
    return df

@st.cache_data
def listar_paises() -> list[str]:
    """Lista de opções para seletor (sem parâmetros -> cacheada)."""
    df = _consultar("SELECT DISTINCT Regiao FROM Pais")
    return df["Regiao"].dropna().tolist()

# ---------- Página Países ----------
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


# ---------- Página Atletas ----------
@st.cache_data(ttl=600)
def idade_por_esporte() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT
            e.Nome                 AS Esporte,
            MIN(c.Idade)           AS Idade_minima,
            ROUND(AVG(c.Idade), 1) AS Idade_media,
            MAX(c.Idade)           AS Idade_maxima,
            COUNT(*)               AS Participacoes_com_idade
        FROM Esporte e
        JOIN Compete_em c ON c.Esporte_Id = e.Id
        WHERE c.Idade IS NOT NULL
        GROUP BY e.Id, e.Nome
        ORDER BY Idade_media DESC
        """
    )
    # AVG/ROUND retornam Decimal no MySQL; converte para float para gráficos e formatação
    df["Idade_media"] = df["Idade_media"].astype(float)
    return df


@st.cache_data(ttl=600)
def atletas_rep_n_paises() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT a.Id, a.Nome,
        COUNT(DISTINCT r.Pais_Noc) AS Qtd_Paises,
        GROUP_CONCAT(DISTINCT r.Pais_Noc ORDER BY r.Jogos_Ano SEPARATOR ', ') AS Noc_Paises,
        GROUP_CONCAT(DISTINCT Pais.Regiao ORDER BY Pais.Regiao SEPARATOR ', ') AS Paises
        FROM Atleta a JOIN Representa r ON a.Id = r.Atleta_Id
        JOIN Pais ON Pais_Noc = Pais.Noc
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
            COUNT(DISTINCT Esporte_Id) AS Qtd_esportes,
            GROUP_CONCAT(DISTINCT Esporte.Nome ORDER BY Esporte.Nome SEPARATOR ', ') AS Esportes,
            GROUP_CONCAT(DISTINCT Pais_Noc ORDER BY Pais_Noc SEPARATOR ', ') AS NOC_paises,
            GROUP_CONCAT(DISTINCT Pais.Regiao ORDER BY Pais.Regiao SEPARATOR ', ') AS Nome_paises

        FROM Atleta
        JOIN Compete_em ON Atleta_Id = Id
        JOIN Esporte ON Esporte.Id = Esporte_Id
        JOIN Representa ON Representa.Atleta_Id     = Compete_em.Atleta_Id
                       AND Representa.Jogos_Ano     = Compete_em.Jogos_Ano
                       AND Representa.Jogos_Estacao = Compete_em.Jogos_Estacao
        JOIN Pais ON Pais_Noc = Pais.Noc
        WHERE Medalha IN ('Ouro', 'Prata', 'Bronze')
          AND Atleta.Id IN (
                SELECT Atleta_Id
                FROM Compete_em
                WHERE Medalha IN ('Ouro', 'Prata', 'Bronze')
                GROUP BY Atleta_Id
                HAVING COUNT(DISTINCT Esporte_Id) > 1
          )
        GROUP BY Atleta.Id, Atleta.Nome
        ORDER BY Qtd_esportes DESC, Atleta.Nome;
        """
    )
    return df

@st.cache_data()
def num_medalhistas_n_esportes_pais() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT
            DISTINCT Pais.Regiao AS Nome_paises,
            COUNT(DISTINCT Atleta.Id) AS Qtd_atletas

        FROM Atleta
        JOIN Compete_em ON Atleta_Id = Id
        JOIN Representa ON Representa.Atleta_Id     = Compete_em.Atleta_Id
                       AND Representa.Jogos_Ano     = Compete_em.Jogos_Ano
                       AND Representa.Jogos_Estacao = Compete_em.Jogos_Estacao
        JOIN Pais ON Pais_Noc = Pais.Noc
        WHERE Medalha IN ('Ouro', 'Prata', 'Bronze')
          AND Atleta.Id IN (
                SELECT Atleta_Id
                FROM Compete_em
                WHERE Medalha IN ('Ouro', 'Prata', 'Bronze')
                GROUP BY Atleta_Id
                HAVING COUNT(DISTINCT Esporte_Id) > 1
          )
        GROUP BY Pais.Regiao
        ORDER BY Qtd_atletas DESC, Nome_paises ASC;
        """
    )
    return df

@st.cache_data(ttl=3600)
def listar_estacoes() -> list[str]:
    df = _consultar(
        "SELECT DISTINCT Jogos_estacao AS Estacao FROM Compete_em ORDER BY Estacao"
    )
    return df["Estacao"].dropna().tolist()

@st.cache_data(ttl=3600)
def atletas_por_estacao() -> pd.DataFrame:
    df = _consultar(
        """
        SELECT
            Atleta.Id                                       AS Id,
            Atleta.nome                                     AS Nome,
            Compete_em.Jogos_estacao                        AS Estacao,
            COUNT(DISTINCT Compete_em.Jogos_ano)            AS Edicoes,
            COALESCE(SUM(Compete_em.Medalha = 'Ouro'), 0)   AS Ouro,
            COALESCE(SUM(Compete_em.Medalha = 'Prata'), 0)  AS Prata,
            COALESCE(SUM(Compete_em.Medalha = 'Bronze'), 0) AS Bronze,
            SUM(Compete_em.Medalha IS NOT NULL)             AS Total
        FROM Atleta
        JOIN Compete_em ON Compete_em.Atleta_id = Atleta.Id
        GROUP BY Atleta.Id, Atleta.nome, Compete_em.Jogos_estacao
        """
    )
    return _inteiros(df, CONTAGENS)

@st.cache_data(ttl=600)
def historico_atleta(atleta_id: int) -> pd.DataFrame:
    return _consultar(
        """
        SELECT
            Atleta.nome                AS Nome,
            Compete_em.Jogos_ano       AS Ano,
            Compete_em.Jogos_estacao   AS Estacao,
            Compete_em.Idade           AS Idade,
            Representa.Pais_Noc        AS Pais_Noc,
            Prova.Modalidade           AS Modalidade,
            Esporte.Nome               AS Esporte,
            Compete_em.Medalha         AS Medalha
        FROM Atleta
        JOIN Compete_em ON Compete_em.Atleta_id = Atleta.Id
        JOIN Representa ON Representa.Atleta_Id    = Compete_em.Atleta_Id
                       AND Representa.Jogos_Ano     = Compete_em.Jogos_Ano
                       AND Representa.Jogos_Estacao = Compete_em.Jogos_Estacao
        JOIN Prova      ON Prova.Id         = Compete_em.Prova_Id
                       AND Prova.Esporte_Id = Compete_em.Esporte_Id
        JOIN Esporte    ON Esporte.Id = Compete_em.Esporte_Id
        WHERE Atleta.Id = %(atleta_id)s
        ORDER BY Ano
        """,
        {"atleta_id": atleta_id},
    )


@st.cache_data(ttl=600)
def estatisticas_idade_por_esporte(estacoes: tuple[str, ...] = ()) -> pd.DataFrame:
    sql = """
        SELECT e.Nome AS Esporte, c.Idade AS Idade
        FROM Esporte e
        JOIN Compete_em c ON c.Esporte_Id = e.Id
        WHERE c.Idade IS NOT NULL
    """
    params = {f"e{i}": est for i, est in enumerate(estacoes)}
    if params:
        marcadores = ", ".join(f"%({nome})s" for nome in params)
        sql += f" AND c.Jogos_estacao IN ({marcadores})"

    df = _consultar(sql, params or None)
    df["Idade"] = df["Idade"].astype(float)

    idade = df.groupby("Esporte")["Idade"]
    resumo = pd.DataFrame(
        {
            "Minima": idade.min(),
            "Q1": idade.quantile(0.25),
            "Mediana": idade.median(),
            "Q3": idade.quantile(0.75),
            "Maxima": idade.max(),
            "Media": idade.mean(),
            "Participacoes": idade.count(),
        }
    ).round(1)
    return resumo.reset_index().sort_values("Mediana", ascending=False, ignore_index=True)

# ---------- Página Edições ----------
@st.cache_data(ttl=600)
def media_participantes_estacao() -> pd.DataFrame:
    df = _consultar(
        """
        select distinct
            r.Jogos_Estacao,
            avg(count(distinct r.Atleta_Id)) over (partition by r.Jogos_Estacao) as media_estacao
        from Representa r
        group by r.Jogos_Ano, r.Jogos_Estacao;
        """
    )
    return df

@st.cache_data(ttl=600)
def edicoes_com_mais_participantes() -> pd.DataFrame:
    df = _consultar(
        """
        select
            Jogos_Ano,
            Jogos_Estacao,
            qtd_atletas
        from
            (select
                r.Jogos_Ano,
                r.Jogos_Estacao,
                count(distinct r.Atleta_Id) as qtd_atletas,
                avg(count(distinct r.Atleta_Id)) over (partition by r.Jogos_Estacao) as media_estacao
            from Representa r
            group by r.Jogos_Ano, r.Jogos_Estacao
        ) as sub
        where qtd_atletas > media_estacao
        order by Jogos_Ano desc;
        """
    )
    return df

@st.cache_data(ttl=600)
def sexo_por_edição() -> pd.DataFrame:
    df = _consultar(
        """
        select j.Ano, j.Estacao, a.Sexo, count(DISTINCT a.Id) as Total_Atletas
        from (
            Jogos j JOIN Compete_em c ON j.Ano = c.Jogos_Ano AND j.Estacao = c.Jogos_Estacao
            JOIN Atleta a ON c.Atleta_Id = a.Id
            )
        group by j.Ano, j.Estacao, a.Sexo
        order by j.Ano asc;
        """
    )
    return df

@st.cache_data(ttl=600)
def cidades_sede() -> pd.DataFrame:
    df = _consultar(
        """
        select Cidade.nome,Sedia.jogos_ano,Sedia.jogos_estacao
        from Cidade
        left join Sedia on Cidade.id = Sedia.Cidade_id
        order by Sedia.jogos_ano,Sedia.Jogos_Estacao;
        """
    )
    return df




# Página Medalhas 
# aba 1 - 1 Quadro de medalhas por país em 1 edição (tabela com seletor de ano e estação)
@st.cache_data(ttl=3600)
def quadro_medalhas_pais(ano: int, estacao: str) -> pd.DataFrame:
    df = _consultar(
        """SELECT p.Noc, p.Regiao AS Pais, 
        SUM(CASE WHEN c.Medalha = 'Ouro' THEN 1 ELSE 0 END) AS Ouro, 
        SUM(CASE WHEN c.Medalha = 'Prata' THEN 1 ELSE 0 END) AS Prata, 
        SUM(CASE WHEN c.Medalha = 'Bronze' THEN 1 ELSE 0 END) AS Bronze, COUNT(c.Medalha) AS Total 
        FROM (
        SELECT DISTINCT r.Pais_Noc, c.Jogos_Ano, c.Jogos_Estacao, c.Esporte_Id, c.Prova_Id, c.Equipe, c.Medalha 
            FROM (Compete_em c JOIN Representa r ON c.Atleta_Id = r.Atleta_Id
        AND 
        c.Jogos_Ano = r.Jogos_Ano 
        AND c.Jogos_Estacao = r.Jogos_Estacao) 
        WHERE (c.Medalha IS NOT NULL 
        AND c.Jogos_Ano = %(ano)s 
        AND c.Jogos_Estacao = %(estacao)s)
        ) AS c JOIN Pais p ON c.Pais_Noc = p.Noc 
        GROUP BY p.Noc 
        ORDER BY Total DESC;""",{"ano": ano, "estacao": estacao},)
    return _inteiros(df, ["Ouro","Prata","Bronze"])


# aba 2 EC Medalhas de um país ao longo dos anos (gráfico de linha decrescente)
@st.cache_data(ttl=3600)
def listar_paises_noc() -> pd.DataFrame:
    return _consultar("SELECT Noc, Regiao FROM Pais WHERE Regiao IS NOT NULL ORDER BY Regiao")

@st.cache_data(ttl=3600)
def linha_do_tempo_pais(noc: str) -> pd.DataFrame:
    return _consultar(
        """select 
            j.Ano,
            j.Estacao,
            count(distinct c.Prova_id,c.Medalha) as qtd_medalhas,
            count(distinct r.Atleta_Id ) as qtd_atletas
        from Jogos j
        left join Representa r on r.Jogos_Ano = j.Ano 
            and r.Jogos_Estacao = j.Estacao
            and r.Pais_Noc = %(noc)s
        left join Compete_em c on c.Jogos_Ano = j.Ano 
            and c.Jogos_Estacao = j.Estacao
            and c.Atleta_id = r.Atleta_id 
        group by j.Ano, j.Estacao
        order by j.Ano, j.Estacao;""",{"noc": noc},)


@st.cache_data(ttl=3600)
def medalhas_pais_por_edicao(noc: str) -> pd.DataFrame:
    return _consultar(
        """select Representa.Pais_Noc as pais,Compete_em.Jogos_Ano as ano, Compete_em.Jogos_Estacao as estacao,
            count(distinct case when Compete_em.Medalha='Ouro' then Compete_em.Prova_Id end) as ouro, 
            count(distinct case when Compete_em.Medalha='Prata' then Compete_em.Prova_Id end) as prata, 
            count(distinct case when Compete_em.Medalha='Bronze' then Compete_em.Prova_Id end) as Bronze, 
            count(distinct Compete_em.Prova_Id, Compete_em.Medalha) as Total
        from Compete_em
        join Representa on Compete_em.Jogos_ano = Representa.Jogos_Ano and 
            Compete_em.Jogos_Estacao = Representa.Jogos_Estacao and 
            Compete_em.Atleta_Id = Representa.Atleta_Id 
        where Pais_Noc = %(noc)s and Compete_em.Medalha is not null
        GROUP BY pais, ano, estacao
        order by ano, estacao;""",{"noc": noc},)
