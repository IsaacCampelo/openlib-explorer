'''Responsável: Emanuelle'''

from functools import reduce
from typing import Optional
from collections import Counter
import pandas as pd
from src.models import Autor, Livro


colunas_livros = [
    "Título", "Autores", "Ano", "Edições", "Páginas", "Idiomas", "E-book",
]
colunas_decadas = ["decada", "quantidade"]
colunas_autores = ["autor", "quantidade"]
colunas_assuntos = ["assunto", "quantidade"]


def decada(ano: int) -> int:
    return (ano // 10) * 10

def livros_para_dataframe(livros: list[Livro]) -> pd.DataFrame:

    if not livros:  # proteção para lista vazia
        return pd.DataFrame(columns=colunas_livros)
         
    linhas = map(
        lambda livro: {
        'Título' : livro.titulo,
        'Autores' : ', '.join(livro.autores or []),
        'Ano' : livro.ano_publicacao,
        'Edições' : livro.qtd_edicoes or 0,
        'Páginas' : livro.paginas_mediana,
        'Idiomas' : ', '.join(livro.idiomas or []),
        'E-book' : 'Sim' if livro.tem_ebook else 'Não',
        },
        livros,
    )
    df = pd.DataFrame(list(linhas), columns=colunas_livros)
    df["Ano"] = df["Ano"].astype("Int64")
    df["Páginas"] = df["Páginas"].astype("Int64")
    return df

def filtrar_livros(livros, ano_min=None, ano_max=None, idioma=None, apenas_ebook=False):

    resultado = list(livros or [])
    # filter mantém os itens para qual o lambda retorna True
    if ano_min is not None:
        resultado = filter(
            lambda livro: livro.ano_publicacao is not None and livro.ano_publicacao >= ano_min,
            resultado)
    if ano_max is not None:
        resultado = filter(
            lambda livro: livro.ano_publicacao is not None and livro.ano_publicacao <= ano_max,
            resultado)
    if idioma:
        resultado = filter(
            lambda livro: idioma in (livro.idiomas or []), resultado)
    if apenas_ebook:
        resultado = filter(lambda livro: livro.tem_ebook, resultado)

    return list(resultado)

def calcular_metricas_livros(livros: list) -> dict:
    if not livros:
        return {"total": 0,
                "media_edicoes": 0.0,
                "media_paginas": 0.0,
                "percentual_ebooks": 0.0}

    total = len(livros)

    soma_edicoes = reduce(lambda acumulador, n: acumulador + n,
                          map(lambda livro: livro.qtd_edicoes or 0, livros), 0)

    paginas = list(filter(lambda pagina: pagina is not None,
                          map(lambda livro: livro.paginas_mediana, livros)))
    
    media_paginas = (reduce(lambda a, b: a + b, paginas, 0) / len(paginas)
                     if paginas else 0.0)

    qtd_ebooks = reduce(lambda acumulador, e: acumulador + (1 if e else 0),
                        map(lambda l: l.tem_ebook, livros), 0)

    return {
        "total": total,
        "media_edicoes": round(soma_edicoes / total, 1),
        "media_paginas": round(media_paginas, 1),
        "percentual_ebooks": round(100 * qtd_ebooks / total, 1),
    }

def agrupar_por_decada(livros: list) -> pd.DataFrame:

    anos = list(filter(lambda ano: ano is not None,
                       map(lambda l: l.ano_publicacao, livros or [])))
    if not anos:
        return pd.DataFrame(columns=colunas_decadas)

    contagem = Counter(map(decada, anos))
    df = pd.DataFrame(sorted(contagem.items()), columns=colunas_decadas)
    return df


def contar_top_autores(livros: list, n: int = 10) -> pd.DataFrame:
    
    nomes = reduce(lambda acumumlador, livro: acumumlador + list(livro.autores or []), livros or [], [])
    if not nomes:
        return pd.DataFrame(columns=colunas_autores)

    top = Counter(nomes).most_common(n)
    return pd.DataFrame(top, columns=colunas_autores)


def contar_assuntos_autor(autor, n: int = 10) -> pd.DataFrame:

    if autor is None:
        return pd.DataFrame(columns=colunas_assuntos)

    assuntos = list(getattr(autor, "assuntos", None) or [])
    for obra in getattr(autor, "obras", None) or []:
        if isinstance(obra, dict):
            assuntos += list(obra.get("assuntos") or [])
        else:
            assuntos += list(getattr(obra, "assuntos", None) or [])

    assuntos = [a.strip() for a in assuntos if a and a.strip()]
    if not assuntos:
        return pd.DataFrame(columns=colunas_assuntos)

    return pd.DataFrame(Counter(assuntos).most_common(n), columns=colunas_assuntos)



