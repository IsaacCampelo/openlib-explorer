"""
ARQUIVO TEMPORÁRIO DE TESTES UNITÁRIOS (Dev 3 + correções em src/processing.py).
Apagar após validação para não interferir no trabalho do Dev 5.
"""

from unittest.mock import MagicMock, patch

import pandas as pd
import plotly.graph_objects as go
import pytest

from src.charts import (
    grafico_barras_ranking,
    grafico_dispersao_edicoes,
    grafico_linha_decadas,
    grafico_rosca_proporcao,
)
from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    ResourceNotFoundError,
)
from src.models import Autor, Livro, ResumoAssunto
from src.processing import (
    agrupar_por_decada,
    calcular_metricas_livros,
    contar_assuntos_autor,
    contar_top_autores,
    livros_para_dataframe,
)
from src.ui import tab_assuntos


@pytest.fixture
def livros_amostra():
    return [
        Livro(
            chave="/works/OL1W",
            titulo="Duna",
            autores=["Frank Herbert"],
            ano_publicacao=1965,
            qtd_edicoes=120,
            paginas_mediana=688,
            idiomas=["eng", "por"],
            tem_ebook=True,
        ),
        Livro(
            chave="/works/OL2W",
            titulo="Fundação",
            autores=["Isaac Asimov"],
            ano_publicacao=1951,
            qtd_edicoes=95,
            paginas_mediana=255,
            idiomas=["eng"],
            tem_ebook=False,
        ),
        Livro(
            chave="/works/OL3W",
            titulo="Eu, Robô",
            autores=["Isaac Asimov"],
            ano_publicacao=None,
            qtd_edicoes=80,
            paginas_mediana=None,
            idiomas=[],
            tem_ebook=True,
        ),
    ]


# ---------------------------------------------------------------------------
# Testes das correções em src/processing.py
# ---------------------------------------------------------------------------


def test_processing_livros_para_dataframe_colunas_e_valores(livros_amostra):
    df = livros_para_dataframe(livros_amostra)

    assert list(df.columns) == [
        "Título",
        "Autores",
        "Ano",
        "Edições",
        "Páginas",
        "Idiomas",
        "E-book",
    ]
    assert len(df) == 3
    assert df.loc[0, "Ano"] == 1965
    assert pd.isna(df.loc[2, "Ano"])
    assert df.loc[0, "Idiomas"] == "eng, por"
    assert df.loc[0, "E-book"] == "Sim"
    assert df.loc[1, "E-book"] == "Não"
    assert not df["E-book"].isna().any()


def test_processing_livros_para_dataframe_vazio():
    df = livros_para_dataframe([])
    assert df.empty
    assert "E-book" in df.columns
    assert "Idiomas" in df.columns


def test_processing_contar_assuntos_autor_com_dicionarios():
    autor = Autor(
        chave="OL34221A",
        nome="Isaac Asimov",
        obras=[
            {"titulo": "Fundação", "assuntos": ["Science Fiction", "Space Opera"]},
            {"titulo": "Eu, Robô", "assuntos": ["Science Fiction", "Robots"]},
        ],
    )
    df = contar_assuntos_autor(autor, n=5)
    assert not df.empty
    assert df.iloc[0]["assunto"] == "Science Fiction"
    assert df.iloc[0]["quantidade"] == 2


# ---------------------------------------------------------------------------
# Testes de src/charts.py (Dev 3)
# ---------------------------------------------------------------------------


def test_grafico_linha_decadas_valido(livros_amostra):
    df_decadas = agrupar_por_decada(livros_amostra)
    fig = grafico_linha_decadas(df_decadas)

    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "scatter"
    assert list(fig.data[0].x) == [1950, 1960]
    assert "Década" in fig.layout.title.text


def test_grafico_linha_decadas_vazio():
    fig = grafico_linha_decadas(pd.DataFrame(columns=["decada", "quantidade"]))
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 0
    assert len(fig.layout.annotations) == 1


def test_grafico_barras_ranking_valido(livros_amostra):
    df_autores = contar_top_autores(livros_amostra, n=10)
    fig = grafico_barras_ranking(
        df_autores,
        x_col="quantidade",
        y_col="autor",
        titulo="Top 10 Autores",
    )

    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "bar"
    assert fig.data[0].orientation == "h"
    assert fig.layout.title.text == "Top 10 Autores"
    assert fig.layout.yaxis.categoryorder == "total ascending"


def test_grafico_barras_ranking_vazio_ou_coluna_inexistente():
    fig_vazio = grafico_barras_ranking(pd.DataFrame(), "quantidade", "autor", "Vazio")
    fig_col = grafico_barras_ranking(
        pd.DataFrame({"outra": [1]}), "quantidade", "autor", "Sem coluna"
    )
    assert len(fig_vazio.data) == 0
    assert len(fig_col.data) == 0


def test_grafico_rosca_proporcao_valido():
    fig = grafico_rosca_proporcao(
        rotulos=["Com E-book", "Sem E-book"],
        valores=[15, 35],
        titulo="Disponibilidade de E-book",
    )

    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1
    assert fig.data[0].type == "pie"
    assert fig.data[0].hole == pytest.approx(0.4)


@pytest.mark.parametrize(
    "rotulos,valores",
    [
        ([], []),
        (["A", "B"], [0, 0]),
        (["A"], [10, 20]),
    ],
)
def test_grafico_rosca_proporcao_invalido_ou_zerado(rotulos, valores):
    fig = grafico_rosca_proporcao(rotulos, valores, "Proporção")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 0
    assert len(fig.layout.annotations) == 1


def test_grafico_dispersao_edicoes_valido(livros_amostra):
    df_livros = livros_para_dataframe(livros_amostra)
    fig = grafico_dispersao_edicoes(df_livros)

    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 2  # "Sim" e "Não"
    total_pontos = sum(len(trace.x) for trace in fig.data)
    assert total_pontos == 2  # O 3º livro tem ano_publicacao=None e deve ser ignorado


def test_grafico_dispersao_edicoes_sem_anos_validos():
    df_sem_ano = livros_para_dataframe(
        [Livro(chave="/works/X", titulo="Sem Ano", ano_publicacao=None, qtd_edicoes=5)]
    )
    fig = grafico_dispersao_edicoes(df_sem_ano)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 0
    assert len(fig.layout.annotations) == 1


# ---------------------------------------------------------------------------
# Testes de src/ui/tab_assuntos.py (Dev 3)
# ---------------------------------------------------------------------------


def _criar_colunas_mock(qtd: int):
    return [MagicMock() for _ in range(qtd)]


def test_tab_assuntos_render_sucesso(livros_amostra):
    resumo = ResumoAssunto(
        assunto="science_fiction",
        total_acervo=25000,
        livros=livros_amostra,
    )
    client = MagicMock()
    client.buscar_por_assunto.return_value = resumo

    tab_assuntos._buscar_assunto_cacheado.clear()

    with patch("src.ui.tab_assuntos.st") as mock_st:
        mock_st.columns.side_effect = lambda spec: _criar_colunas_mock(
            len(spec) if isinstance(spec, list) else spec
        )
        mock_st.selectbox.return_value = "science_fiction"
        mock_st.text_input.return_value = ""
        mock_st.slider.return_value = 50
        mock_st.spinner.return_value.__enter__.return_value = None

        tab_assuntos.render(client)

        client.buscar_por_assunto.assert_called_once_with("science_fiction", limite=50)
        assert mock_st.plotly_chart.call_count == 2
        assert mock_st.dataframe.call_count == 1

        df_exibido = mock_st.dataframe.call_args.args[0]
        assert list(df_exibido.columns) == ["Título", "Autores", "Ano", "Edições", "E-book"]
        assert list(df_exibido["Edições"]) == [120, 95, 80]


def test_tab_assuntos_assunto_personalizado_sobrescreve_sugerido(livros_amostra):
    resumo = ResumoAssunto(assunto="machine_learning", total_acervo=500, livros=livros_amostra)
    client = MagicMock()
    client.buscar_por_assunto.return_value = resumo

    tab_assuntos._buscar_assunto_cacheado.clear()

    with patch("src.ui.tab_assuntos.st") as mock_st:
        mock_st.columns.side_effect = lambda spec: _criar_colunas_mock(
            len(spec) if isinstance(spec, list) else spec
        )
        mock_st.selectbox.return_value = "science_fiction"
        mock_st.text_input.return_value = "  machine learning  "
        mock_st.slider.return_value = 30
        mock_st.spinner.return_value.__enter__.return_value = None

        tab_assuntos.render(client)

        client.buscar_por_assunto.assert_called_once_with("machine learning", limite=30)


@pytest.mark.parametrize(
    "excecao,metodo_esperado",
    [
        (EmptyResultsError("Sem resultados"), "warning"),
        (ResourceNotFoundError("Não encontrado"), "warning"),
        (APIConnectionError("Sem internet"), "error"),
    ],
)
def test_tab_assuntos_tratamento_excecoes(excecao, metodo_esperado):
    client = MagicMock()
    client.buscar_por_assunto.side_effect = excecao

    tab_assuntos._buscar_assunto_cacheado.clear()

    with patch("src.ui.tab_assuntos.st") as mock_st:
        mock_st.columns.side_effect = lambda spec: _criar_colunas_mock(
            len(spec) if isinstance(spec, list) else spec
        )
        mock_st.selectbox.return_value = "history"
        mock_st.text_input.return_value = ""
        mock_st.slider.return_value = 50
        mock_st.spinner.return_value.__enter__.return_value = None

        tab_assuntos.render(client)

        getattr(mock_st, metodo_esperado).assert_called_once()
        mock_st.plotly_chart.assert_not_called()
        mock_st.dataframe.assert_not_called()
