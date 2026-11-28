"""
Testes unitários das funções de processamento e programação funcional (src/processing.py).
Responsável: Dev 5
"""

import pytest

from src.models import Livro
from src.processing import (
    agrupar_por_decada,
    calcular_metricas_livros,
    filtrar_livros,
    livros_para_dataframe,
)


@pytest.fixture
def livros_exemplo():
    return [
        Livro(
            chave="/works/1",
            titulo="Livro A",
            autores=["Autor 1"],
            ano_publicacao=1995,
            qtd_edicoes=10,
            paginas_mediana=200,
            idiomas=["por"],
            tem_ebook=True,
        ),
        Livro(
            chave="/works/2",
            titulo="Livro B",
            autores=["Autor 2"],
            ano_publicacao=2010,
            qtd_edicoes=20,
            paginas_mediana=None,
            idiomas=["eng"],
            tem_ebook=False,
        ),
    ]


@pytest.mark.skip(reason="Habilitar após Dev 2 implementar src/processing.py")
def test_filtrar_livros_por_ano(livros_exemplo):
    filtrados = filtrar_livros(livros_exemplo, ano_min=2000)
    assert len(filtrados) == 1
    assert filtrados[0].titulo == "Livro B"


@pytest.mark.skip(reason="Habilitar após Dev 2 implementar src/processing.py")
def test_calcular_metricas_lista_vazia():
    metricas = calcular_metricas_livros([])
    assert metricas["total"] == 0
