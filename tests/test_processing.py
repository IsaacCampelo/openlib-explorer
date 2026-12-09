"""
Testes unitários das funções de processamento e programação funcional (src/processing.py).
Responsável: Thyego
"""

import pandas as pd
import pytest

from src.models import Autor, Livro
from src.processing import (
    agrupar_por_decada,
    calcular_metricas_livros,
    contar_assuntos_autor,
    contar_top_autores,
    decada,
    filtrar_livros,
    livros_para_dataframe,
)


@pytest.fixture
def livros_exemplo():
    """Cria uma lista padrão de livros para ser reutilizada nos testes."""
    return [
        Livro(
            chave="/works/1",
            titulo="Fundação",
            autores=["Isaac Asimov"],
            ano_publicacao=1951,
            qtd_edicoes=10,
            paginas_mediana=200,
            idiomas=["eng", "por"],
            tem_ebook=True,
        ),
        Livro(
            chave="/works/2",
            titulo="O Cair da Noite",
            autores=["Isaac Asimov", "Robert Silverberg"],
            ano_publicacao=1992,
            qtd_edicoes=20,
            paginas_mediana=400,
            idiomas=["eng"],
            tem_ebook=False,
        ),
        Livro(
            chave="/works/3",
            titulo="Duna",
            autores=["Frank Herbert"],
            ano_publicacao=1965,
            qtd_edicoes=30,
            paginas_mediana=None,  # Sem informação de páginas
            idiomas=["por"],
            tem_ebook=True,
        ),
    ]


# ---------------------------------------------------------------------------
# 1. Conversão para DataFrame e cálculo de década
# ---------------------------------------------------------------------------


def test_decada():
    assert decada(1995) == 1990


def test_livros_para_dataframe_vazio():
    df = livros_para_dataframe([])
    assert df.empty


def test_livros_para_dataframe_converte_colunas(livros_exemplo):
    df = livros_para_dataframe(livros_exemplo)

    assert len(df) == 3
    assert df.loc[0, "Título"] == "Fundação"
    assert df.loc[0, "Idiomas"] == "eng, por"
    assert df.loc[0, "E-book"] == "Sim"
    assert df.loc[1, "E-book"] == "Não"


# ---------------------------------------------------------------------------
# 2. Filtros de livros
# ---------------------------------------------------------------------------


def test_filtrar_livros_por_ano(livros_exemplo):
    filtrados = filtrar_livros(livros_exemplo, ano_min=1960, ano_max=1995)
    titulos = [livro.titulo for livro in filtrados]

    assert titulos == ["O Cair da Noite", "Duna"]


def test_filtrar_livros_por_idioma(livros_exemplo):
    filtrados = filtrar_livros(livros_exemplo, idioma="por")
    titulos = [livro.titulo for livro in filtrados]

    assert titulos == ["Fundação", "Duna"]


def test_filtrar_livros_apenas_ebook(livros_exemplo):
    filtrados = filtrar_livros(livros_exemplo, apenas_ebook=True)
    titulos = [livro.titulo for livro in filtrados]

    assert titulos == ["Fundação", "Duna"]


# ---------------------------------------------------------------------------
# 3. Métricas e agrupamentos
# ---------------------------------------------------------------------------


def test_calcular_metricas_lista_vazia():
    metricas = calcular_metricas_livros([])

    assert metricas == {
        "total": 0,
        "media_edicoes": 0.0,
        "media_paginas": 0.0,
        "percentual_ebooks": 0.0,
    }


def test_calcular_metricas_livros(livros_exemplo):
    metricas = calcular_metricas_livros(livros_exemplo)

    # Edições: (10 + 20 + 30) / 3 = 20.0
    # Páginas: (200 + 400) / 2 = 300.0 (ignora o livro com None)
    # E-books: 2 de 3 livros = 66.7%
    assert metricas == {
        "total": 3,
        "media_edicoes": 20.0,
        "media_paginas": 300.0,
        "percentual_ebooks": 66.7,
    }


def test_agrupar_por_decada(livros_exemplo):
    df = agrupar_por_decada(livros_exemplo)

    assert list(df["decada"]) == [1950, 1960, 1990]
    assert list(df["quantidade"]) == [1, 1, 1]


def test_contar_top_autores(livros_exemplo):
    df = contar_top_autores(livros_exemplo, n=2)

    # Isaac Asimov aparece em 2 livros da lista
    assert df.iloc[0]["autor"] == "Isaac Asimov"
    assert df.iloc[0]["quantidade"] == 2


def test_contar_assuntos_autor():
    autor = Autor(
        chave="OL34221A",
        nome="Isaac Asimov",
        obras=[
            {"titulo": "Fundação", "assuntos": ["Science Fiction", "Space Opera"]},
            {"titulo": "Eu, Robô", "assuntos": ["Science Fiction", "Robots"]},
        ],
    )

    df = contar_assuntos_autor(autor, n=2)

    assert df.iloc[0]["assunto"] == "Science Fiction"
    assert df.iloc[0]["quantidade"] == 2


def test_contar_assuntos_autor_none():
    df = contar_assuntos_autor(None)
    assert df.empty