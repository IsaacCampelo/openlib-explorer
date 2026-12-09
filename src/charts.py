"""
Funções geradoras dos 4 tipos distintos de gráficos interativos em Plotly Express:
1. Linha (evolução por década)
2. Barras Horizontais (ranking de autores/temas)
3. Pizza/Rosca (proporções)
4. Dispersão (ano vs. nº de edições)

Responsável: João Victor
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


_ROTULOS_PADRAO = {
    "decada": "Década",
    "quantidade": "Quantidade de Obras",
    "autor": "Autor",
    "assunto": "Assunto",
    "Ano": "Ano de Publicação",
    "Edições": "Número de Edições",
    "E-book": "Possui E-book",
}


def _grafico_vazio(
    titulo: str,
    mensagem: str = "Sem dados disponíveis para exibição.",
) -> go.Figure:
    """Retorna uma figura Plotly limpa com mensagem informativa para cenários sem dados."""
    fig = go.Figure()
    fig.add_annotation(
        text=mensagem,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font={"size": 15, "color": "#6B7280"},
    )
    fig.update_layout(
        title=titulo,
        xaxis={"visible": False},
        yaxis={"visible": False},
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
    )
    return fig


def grafico_linha_decadas(df_decadas: pd.DataFrame) -> go.Figure:
    """Tipo 1: Gráfico de Linha — quantidade de livros publicados por década."""
    titulo = "Publicações por Década"

    if (
        df_decadas is None
        or df_decadas.empty
        or not {"decada", "quantidade"}.issubset(df_decadas.columns)
    ):
        return _grafico_vazio(titulo)

    df = df_decadas[["decada", "quantidade"]].copy()
    df["decada"] = pd.to_numeric(df["decada"], errors="coerce")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    df = df.dropna(subset=["decada", "quantidade"]).sort_values("decada")

    if df.empty:
        return _grafico_vazio(titulo)

    fig = px.line(
        df,
        x="decada",
        y="quantidade",
        markers=True,
        title=titulo,
        labels={
            "decada": "Década",
            "quantidade": "Quantidade de Livros",
        },
    )
    fig.update_traces(line={"width": 3}, marker={"size": 8})
    fig.update_layout(
        hovermode="x unified",
        xaxis_title="Década",
        yaxis_title="Quantidade de Livros",
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
    )
    return fig


def grafico_barras_ranking(
    df_ranking: pd.DataFrame,
    x_col: str,
    y_col: str,
    titulo: str,
) -> go.Figure:
    """Tipo 2: Gráfico de Barras Horizontais — top autores ou top assuntos.

    Args:
        df_ranking: DataFrame com os dados do ranking.
        x_col: Nome da coluna numérica (eixo horizontal, ex.: 'quantidade').
        y_col: Nome da coluna categórica (eixo vertical, ex.: 'autor' ou 'assunto').
        titulo: Título do gráfico em português.
    """
    if (
        df_ranking is None
        or df_ranking.empty
        or x_col not in df_ranking.columns
        or y_col not in df_ranking.columns
    ):
        return _grafico_vazio(titulo)

    df = df_ranking[[x_col, y_col]].copy()
    df[x_col] = pd.to_numeric(df[x_col], errors="coerce")
    df = df.dropna(subset=[x_col, y_col])
    df = df[df[y_col].astype(str).str.strip() != ""]

    if df.empty:
        return _grafico_vazio(titulo)

    rotulo_x = _ROTULOS_PADRAO.get(x_col, x_col.replace("_", " ").capitalize())
    rotulo_y = _ROTULOS_PADRAO.get(y_col, y_col.replace("_", " ").capitalize())

    fig = px.bar(
        df,
        x=x_col,
        y=y_col,
        orientation="h",
        title=titulo,
        text=x_col,
        labels={
            x_col: rotulo_x,
            y_col: rotulo_y,
        },
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        xaxis_title=rotulo_x,
        yaxis_title=rotulo_y,
        margin={"l": 20, "r": 30, "t": 50, "b": 20},
    )
    return fig


def grafico_rosca_proporcao(
    rotulos: list[str],
    valores: list[int],
    titulo: str,
) -> go.Figure:
    """Tipo 3: Gráfico de Pizza/Rosca — proporções (ex.: e-book ou catalogação)."""
    if not rotulos or not valores or len(rotulos) != len(valores):
        return _grafico_vazio(titulo)

    pares_validos = [
        (str(rotulo), valor)
        for rotulo, valor in zip(rotulos, valores)
        if valor is not None and not isinstance(valor, bool) and valor > 0
    ]

    if not pares_validos:
        return _grafico_vazio(titulo)

    nomes_filtrados = [p[0] for p in pares_validos]
    valores_filtrados = [p[1] for p in pares_validos]

    fig = px.pie(
        names=nomes_filtrados,
        values=valores_filtrados,
        title=titulo,
        hole=0.4,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(
        legend_title_text="Categoria",
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
    )
    return fig


def grafico_dispersao_edicoes(df_livros: pd.DataFrame) -> go.Figure:
    """Tipo 4: Gráfico de Dispersão — ano de publicação (X) vs. nº de edições (Y)."""
    titulo = "Ano de Publicação vs. Número de Edições"

    if (
        df_livros is None
        or df_livros.empty
        or not {"Ano", "Edições"}.issubset(df_livros.columns)
    ):
        return _grafico_vazio(titulo)

    df = df_livros.copy()
    df["Ano"] = pd.to_numeric(df["Ano"], errors="coerce")
    df["Edições"] = pd.to_numeric(df["Edições"], errors="coerce")
    df = df.dropna(subset=["Ano", "Edições"])

    if df.empty:
        return _grafico_vazio(
            titulo,
            "Não há obras com ano de publicação e número de edições disponíveis.",
        )

    possui_ebook = "E-book" in df.columns
    if possui_ebook:
        df["E-book"] = df["E-book"].fillna("Não informado").astype(str)

    hover_name = "Título" if "Título" in df.columns else None
    hover_data = [col for col in ("Autores", "Ano", "Edições") if col in df.columns]

    fig = px.scatter(
        df,
        x="Ano",
        y="Edições",
        color="E-book" if possui_ebook else None,
        hover_name=hover_name,
        hover_data=hover_data,
        title=titulo,
        labels={
            "Ano": "Ano de Publicação",
            "Edições": "Número de Edições",
            "E-book": "Possui E-book",
        },
        color_discrete_map={
            "Sim": "#2E86AB",
            "Não": "#E07A5F",
            "Não informado": "#9CA3AF",
        },
    )
    fig.update_traces(marker={"size": 10, "opacity": 0.8})
    fig.update_layout(
        xaxis_title="Ano de Publicação",
        yaxis_title="Número de Edições",
        legend_title_text="Possui E-book",
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
    )
    return fig
