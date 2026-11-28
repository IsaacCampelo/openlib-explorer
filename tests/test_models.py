"""
Testes unitários dos modelos de domínio (src/models.py).
Responsável: Dev 5
"""

from src.models import Autor, Livro, ResumoAssunto


def test_livro_decada_publicacao_valida():
    livro = Livro(chave="/works/OL1W", titulo="Duna", ano_publicacao=1965)
    assert livro.decada_publicacao() == 1960


def test_livro_decada_publicacao_ausente():
    livro = Livro(chave="/works/OL2W", titulo="Sem Ano", ano_publicacao=None)
    assert livro.decada_publicacao() is None


def test_autor_valores_padrao():
    autor = Autor(chave="OL23919A", nome="Autor Exemplo")
    assert autor.biografia == "Biografia indisponível."
    assert autor.total_obras == 0
    assert autor.obras == []


def test_resumo_assunto_criacao():
    resumo = ResumoAssunto(assunto="science_fiction", total_acervo=1200)
    assert resumo.assunto == "science_fiction"
    assert resumo.total_acervo == 1200
    assert resumo.livros == []
