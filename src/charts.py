"""
Funções geradoras dos 4 tipos distintos de gráficos interativos em Plotly Express:
1. Linha (evolução por década)
2. Barras Horizontais (ranking de autores/temas)
3. Pizza/Rosca (proporções)
4. Dispersão (ano vs. nº de edições)

Responsável: Dev 3
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def grafico_linha_decadas(df_decadas: pd.DataFrame) -> go.Figure:
    """Tipo 1: Gráfico de Linha — quantidade de livros publicados por década."""
    # TODO (Dev 3): Gerar gráfico de linha com px.line tratando df_decadas vazio.
    raise NotImplementedError("Dev 3: implementar grafico_linha_decadas")


def grafico_barras_ranking(
    df_ranking: pd.DataFrame,
    x_col: str,
    y_col: str,
    titulo: str,
) -> go.Figure:
    """Tipo 2: Gráfico de Barras Horizontais — top autores ou top assuntos."""
    # TODO (Dev 3): Gerar gráfico de barras horizontais com px.bar tratando df_ranking vazio.
    raise NotImplementedError("Dev 3: implementar grafico_barras_ranking")


def grafico_rosca_proporcao(
    rotulos: list[str],
    valores: list[int],
    titulo: str,
) -> go.Figure:
    """Tipo 3: Gráfico de Pizza/Rosca — proporções (ex.: e-book ou catalogação)."""
    # TODO (Dev 3): Gerar gráfico de rosca (px.pie com hole=0.4) tratando valores vazios/zerados.
    raise NotImplementedError("Dev 3: implementar grafico_rosca_proporcao")


def grafico_dispersao_edicoes(df_livros: pd.DataFrame) -> go.Figure:
    """Tipo 4: Gráfico de Dispersão — ano de publicação (X) vs. nº de edições (Y)."""
    # TODO (Dev 3): Gerar gráfico de dispersão com px.scatter (hover com título e cor por e-book).
    raise NotImplementedError("Dev 3: implementar grafico_dispersao_edicoes")
