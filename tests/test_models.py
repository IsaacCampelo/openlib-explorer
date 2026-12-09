"""
Testes unitários dos modelos de domínio (src/models.py) e exceções (src/exceptions.py).
Responsável: Thyego
"""

import pytest

from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    OpenLibraryError,
    ResourceNotFoundError,
)
from src.models import Autor, Livro, ResumoAssunto


# ---------------------------------------------------------------------------
# 1. Testes da classe Livro
# ---------------------------------------------------------------------------


def test_livro_calcula_decada_corretamente():
    # 1. Preparar
    livro = Livro(chave="/works/OL1W", titulo="Duna", ano_publicacao=1965)

    # 2. Agir
    resultado = livro.decada_publicacao()

    # 3. Verificar
    assert resultado == 1960


def test_livro_sem_ano_retorna_decada_none():
    livro = Livro(chave="/works/OL2W", titulo="Sem Ano", ano_publicacao=None)
    assert livro.decada_publicacao() is None


def test_livro_formata_varios_autores():
    livro = Livro(
        chave="/works/OL3W",
        titulo="Belas Maldições",
        autores=["Neil Gaiman", "Terry Pratchett"],
    )
    assert livro.autores_formatados() == "Neil Gaiman, Terry Pratchett"


def test_livro_sem_autores_retorna_texto_padrao():
    livro = Livro(chave="/works/OL4W", titulo="Anônimo", autores=[])
    assert livro.autores_formatados() == "Autor não informado"


def test_livro_resumo_curto_com_ano():
    livro = Livro(
        chave="/works/OL5W",
        titulo="Duna",
        autores=["Frank Herbert"],
        ano_publicacao=1965,
    )
    assert livro.resumo_curto() == "Duna — Frank Herbert (1965)"


def test_livro_criado_a_partir_do_json_da_busca():
    # Simula o dicionário (JSON) que a Search API da Open Library devolve
    json_da_api = {
        "key": "/works/OL45804W",
        "title": "Fantastic Mr. Fox",
        "author_name": ["Roald Dahl"],
        "author_key": ["/authors/OL34184A"],
        "first_publish_year": 1970,
        "edition_count": 42,
        "number_of_pages_median": 96,
        "language": ["eng", "por"],
        "ebook_count_i": 3,
        "subject": ["Ficção", "Infantil"],
    }

    livro = Livro.from_search_json(json_da_api)

    assert livro.titulo == "Fantastic Mr. Fox"
    assert livro.chaves_autores == ["OL34184A"]  # remove o prefixo '/authors/'
    assert livro.tem_ebook is True


def test_livro_criado_a_partir_do_json_de_assunto():
    json_work = {
        "key": "/works/OL102749W",
        "title": "Dune",
        "authors": [{"name": "Frank Herbert", "key": "/authors/OL79034A"}],
        "first_publish_year": 1965,
        "edition_count": 150,
        "availability": {"is_readable": True},
    }

    livro = Livro.from_subject_work_json(json_work)

    assert livro.titulo == "Dune"
    assert livro.autores == ["Frank Herbert"]
    assert livro.tem_ebook is True


# ---------------------------------------------------------------------------
# 2. Testes da classe Autor
# ---------------------------------------------------------------------------


def test_autor_valores_padrao():
    autor = Autor(chave="OL23919A", nome="Autor Exemplo")
    assert autor.biografia == "Biografia indisponível."
    assert autor.total_obras == 0


def test_autor_periodo_vida_completo():
    autor = Autor(
        chave="OL34184A",
        nome="Machado de Assis",
        data_nascimento="1839",
        data_falecimento="1908",
    )
    assert autor.periodo_vida() == "1839 – 1908"


def test_autor_normaliza_biografia_em_formato_dicionario():
    # A Open Library às vezes manda a bio como texto e às vezes como {"value": "..."}
    bio_dict = {"type": "/type/text", "value": "  Escritor brasileiro.  "}
    assert Autor.normalizar_biografia(bio_dict) == "Escritor brasileiro."


def test_autor_extrai_assuntos_unicos_das_obras():
    autor = Autor(
        chave="OL1A",
        nome="Isaac Asimov",
        obras=[
            {"titulo": "Fundação", "assuntos": ["Sci-Fi", "Espaço"]},
            {"titulo": "Eu, Robô", "assuntos": ["Sci-Fi", "Robôs"]},
        ],
    )
    # Como retorna um conjunto (set), "Sci-Fi" não aparece repetido
    assert autor.assuntos_unicos() == {"Sci-Fi", "Espaço", "Robôs"}


# ---------------------------------------------------------------------------
# 3. Testes de ResumoAssunto e Exceções
# ---------------------------------------------------------------------------


def test_resumo_assunto_conta_amostra():
    livros = [Livro(chave="/works/1", titulo="A"), Livro(chave="/works/2", titulo="B")]
    resumo = ResumoAssunto(assunto="science_fiction", total_acervo=1200, livros=livros)

    assert resumo.total_acervo == 1200
    assert resumo.total_amostra() == 2


def test_excecoes_herdam_de_open_library_error():
    erro = EmptyResultsError("Nada encontrado")
    assert isinstance(erro, OpenLibraryError)
    assert erro.message == "Nada encontrado"