import altair as alt

ROTULO_ESTACAO = {"Summer": "Verão", "Winter": "Inverno"}  # ajuste aos valores do seu banco
TIPOS_MEDALHA = ["Ouro", "Prata", "Bronze"]
CORES_MEDALHA = ["#FFD700", "#C0C0C0", "#CD7F32"]


def nome_estacao(valor: str) -> str:
    return ROTULO_ESTACAO.get(valor, valor)


def boxplot_idade(dados):
    y = alt.Y("Esporte:N", title=None,
              sort=alt.EncodingSortField("Mediana", order="descending"))
    tooltip = ["Esporte", "Minima", "Q1", "Mediana", "Q3", "Maxima", "Media", "Participacoes"]
    base = alt.Chart(dados)

    linha = base.mark_rule(color="#94a3b8", size=1.5).encode(
        y=y, x=alt.X("Minima:Q", title="Idade", scale=alt.Scale(zero=False)),
        x2="Maxima:Q", tooltip=tooltip,
    )
    caixa = base.mark_bar(size=12, color="#3b82f6").encode(
        y=y, x="Q1:Q", x2="Q3:Q", tooltip=tooltip
    )
    mediana = base.mark_tick(color="white", thickness=2, size=12).encode(
        y=y, x="Mediana:Q", tooltip=tooltip
    )
    return (linha + caixa + mediana).properties(height=alt.Step(24))


def dispersao(dados, destaque_id=None):
    """Um ponto por atleta; o `destaque_id` (se estiver em `dados`) fica em vermelho."""
    dados = dados[["Id", "Nome", "Edicoes", "Total", "Edicoes_j", "Total_j"]]
    tooltip = ["Nome", "Edicoes", "Total"]
    x = alt.X("Edicoes_j:Q", title="Edições", axis=alt.Axis(tickMinStep=1))
    y = alt.Y("Total_j:Q", title="Total de medalhas", axis=alt.Axis(tickMinStep=1))

    selecao = alt.selection_point(name="ponto", fields=["Id"])
    grafico = (
        alt.Chart(dados)
        .mark_circle(size=25, opacity=0.35)
        .encode(x=x, y=y, tooltip=tooltip)
        .add_params(selecao)
    )
    if destaque_id is not None:
        destaque = dados[dados["Id"] == destaque_id]
        if not destaque.empty:
            grafico = grafico + alt.Chart(destaque).mark_circle(
                size=200, color="red", opacity=1
            ).encode(x=x, y=y, tooltip=tooltip)
    return grafico.properties(height=400)


def barras_medalhas(medalhas):
    """`medalhas`: linhas do histórico com Medalha preenchida."""
    medalhas = medalhas.assign(
        Edicao=medalhas["Ano"].astype(str) + " " + medalhas["Estacao"].map(nome_estacao)
    )
    ordem_edicoes = medalhas.sort_values("Ano")["Edicao"].drop_duplicates().tolist()

    por_edicao = (
        medalhas.groupby(["Edicao", "Medalha"], as_index=False)
        .size()
        .rename(columns={"size": "Quantidade"})
    )
    posicao = {tipo: i for i, tipo in enumerate(TIPOS_MEDALHA)}
    por_edicao["Ordem"] = por_edicao["Medalha"].map(posicao).fillna(len(posicao))

    return (
        alt.Chart(por_edicao)
        .mark_bar()
        .encode(
            y=alt.Y("Edicao:N", sort=ordem_edicoes, title=None),
            x=alt.X("Quantidade:Q", title="Medalhas",
                    axis=alt.Axis(tickMinStep=1, format="d")),
            color=alt.Color(
                "Medalha:N", title="Medalha",
                scale=alt.Scale(domain=TIPOS_MEDALHA, range=CORES_MEDALHA),
                legend=alt.Legend(values=TIPOS_MEDALHA),
            ),
            order=alt.Order("Ordem:Q", sort="ascending"),
            tooltip=["Edicao", "Medalha", "Quantidade"],
        )
        .properties(height=alt.Step(28))
    )



def linha_tempo(dados, coluna, titulo):
    # uma linha por estação; edições sem participação ficam com 0
    dados = dados.assign(Estacao=dados["Estacao"].map(nome_estacao))
    return alt.Chart(dados).mark_line(point=True).encode(
        x=alt.X("Ano:Q", title=None, axis=alt.Axis(format="d")),
        y=alt.Y(f"{coluna}:Q", title=titulo, axis=alt.Axis(tickMinStep=1, format="d")),
        color=alt.Color("Estacao:N", title="Estação"),
        tooltip=["Ano", "Estacao", coluna]).properties(height=350)


def barras_tipo_medalha(dados):
    # uma linha por edição, com as colunas Ouro, Prata e Bronze
    dados = dados.sort_values(["Ano", "Estacao"])
    dados["Edicao"] = dados["Ano"].astype(str) + " " + dados["Estacao"].map(nome_estacao)
    longo = dados.melt(id_vars="Edicao", value_vars=TIPOS_MEDALHA, var_name="Medalha", value_name="Quantidade")
    longo["Ordem"] = longo["Medalha"].map(TIPOS_MEDALHA.index)
    return alt.Chart(longo).mark_bar().encode(
        x=alt.X("Edicao:N", sort=dados["Edicao"].tolist(), title=None),
        y=alt.Y("Quantidade:Q", title="Medalhas", axis=alt.Axis(tickMinStep=1, format="d")),
        color=alt.Color("Medalha:N", scale=alt.Scale(domain=TIPOS_MEDALHA, range=CORES_MEDALHA)),
        order="Ordem:Q", tooltip=["Edicao", "Medalha", "Quantidade"]).properties(height=350)