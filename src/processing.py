"""
Funções puras de limpeza, filtragem, agregação e cálculo de métricas.
Deve empregar conceitos de Programação Funcional (filter, map, reduce, lambda, comprehensions) + Pandas.

Responsável: Dev 2
"""

from functools import reduce
from typing import Optional

import pandas as pd

from src.models import Autor, Livro


def livros_para_dataframe(livros: list[Livro]) -> pd.DataFrame:
    """Converte uma lista de objetos Livro em um DataFrame pronto para exibição e gráficos."""
    # TODO (Dev 2): Converter lista de Livro em DataFrame com colunas amigáveis,
    # tratando corretamente o caso de lista vazia.
    raise NotImplementedError("Dev 2: implementar livros_para_dataframe")


def filtrar_livros(
    livros: list[Livro],
    ano_min: Optional[int] = None,
    ano_max: Optional[int] = None,
    idioma: Optional[str] = None,
    apenas_ebook: bool = False,
) -> list[Livro]:
    """Filtra livros dinamicamente usando filter + lambda."""
    # TODO (Dev 2): Aplicar filter + lambda para ano_min, ano_max, idioma e apenas_ebook.
    raise NotImplementedError("Dev 2: implementar filtrar_livros")


def calcular_metricas_livros(livros: list[Livro]) -> dict:
    """
    Retorna dicionário com métricas agregadas:
    - total
    - media_edicoes
    - media_paginas (ignorando valores None)
    - percentual_ebook
    - ano_mais_antigo
    - ano_mais_recente
    Deve usar map/reduce e evitar ZeroDivisionError para listas vazias.
    """
    # TODO (Dev 2): Implementar cálculos com map/reduce tratando lista vazia e None.
    raise NotImplementedError("Dev 2: implementar calcular_metricas_livros")


def agrupar_por_decada(livros: list[Livro]) -> pd.DataFrame:
    """Retorna DataFrame com colunas ['decada', 'quantidade'] ordenado por década."""
    # TODO (Dev 2): Agrupar livros pela década usando livro.decada_publicacao().
    raise NotImplementedError("Dev 2: implementar agrupar_por_decada")


def contar_top_autores(livros: list[Livro], top_n: int = 10) -> pd.DataFrame:
    """Retorna DataFrame com colunas ['autor', 'qtd_obras'] com os top_n autores."""
    # TODO (Dev 2): Contar frequência de autores nos livros e retornar os top_n.
    raise NotImplementedError("Dev 2: implementar contar_top_autores")


def contar_assuntos_autor(autor: Autor, top_n: int = 10) -> pd.DataFrame:
    """Retorna DataFrame com colunas ['assunto', 'frequencia'] com os top_n assuntos do autor."""
    # TODO (Dev 2): Contar frequência de assuntos nas obras do autor.
    raise NotImplementedError("Dev 2: implementar contar_assuntos_autor")
