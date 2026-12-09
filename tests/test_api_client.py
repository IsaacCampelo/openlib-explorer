"""
Testes unitários do cliente da Open Library usando unittest.mock (sem depender de internet).
Responsável: Thyego
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from src.api_client import OpenLibraryClient
from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    ResourceNotFoundError,
)


def _criar_resposta_falsa(status_code: int = 200, json_data: dict = None):
    """Função auxiliar para montar uma resposta HTTP simulada."""
    resposta = MagicMock()
    resposta.status_code = status_code
    resposta.json.return_value = json_data
    return resposta


# ---------------------------------------------------------------------------
# 1. Testes da Search API (buscar_livros)
# ---------------------------------------------------------------------------


@patch("src.api_client.requests.get")
def test_buscar_livros_sucesso(mock_get):
    # 1. Preparar: configuramos o dublê do requests.get para devolver 1 livro
    mock_get.return_value = _criar_resposta_falsa(
        status_code=200,
        json_data={
            "docs": [
                {
                    "key": "/works/OL45804W",
                    "title": "Fantastic Mr. Fox",
                    "author_name": ["Roald Dahl"],
                    "author_key": ["OL34184A"],
                    "first_publish_year": 1970,
                    "edition_count": 42,
                }
            ]
        },
    )

    # 2. Agir
    client = OpenLibraryClient()
    livros = client.buscar_livros("Fantastic Mr. Fox")

    # 3. Verificar
    assert len(livros) == 1
    assert livros[0].titulo == "Fantastic Mr. Fox"
    assert livros[0].autores == ["Roald Dahl"]


def test_buscar_livros_termo_vazio_lanca_erro():
    client = OpenLibraryClient()

    # Verifica se o cliente bloqueia busca vazia antes mesmo de chamar a API
    with pytest.raises(EmptyResultsError):
        client.buscar_livros("   ")


def test_buscar_livros_campo_invalido_lanca_erro():
    client = OpenLibraryClient()

    with pytest.raises(ValueError):
        client.buscar_livros("Duna", campo="isbn_inexistente")


@patch("src.api_client.requests.get")
def test_buscar_livros_sem_resultados_lanca_erro(mock_get):
    mock_get.return_value = _criar_resposta_falsa(status_code=200, json_data={"docs": []})
    client = OpenLibraryClient()

    with pytest.raises(EmptyResultsError):
        client.buscar_livros("livro_que_nao_existe")


# ---------------------------------------------------------------------------
# 2. Testes da Authors API (buscar_autor_por_chave)
# ---------------------------------------------------------------------------


@patch("src.api_client.requests.get")
def test_buscar_autor_por_chave_sucesso(mock_get):
    # Como buscar_autor_por_chave faz DUAS chamadas GET seguidas (perfil + obras),
    # usamos side_effect com uma lista contendo as duas respostas em ordem.
    resposta_perfil = _criar_resposta_falsa(
        status_code=200,
        json_data={
            "key": "/authors/OL34184A",
            "name": "Roald Dahl",
            "birth_date": "1916",
            "bio": "Escritor britânico.",
        },
    )
    resposta_obras = _criar_resposta_falsa(
        status_code=200,
        json_data={
            "size": 85,
            "entries": [
                {"title": "Matilda", "subjects": ["Magia"]},
            ],
        },
    )
    mock_get.side_effect = [resposta_perfil, resposta_obras]

    client = OpenLibraryClient()
    autor = client.buscar_autor_por_chave("OL34184A")

    assert autor.nome == "Roald Dahl"
    assert autor.total_obras == 85
    assert len(autor.obras) == 1


@patch("src.api_client.requests.get")
def test_buscar_autor_nao_encontrado_404(mock_get):
    mock_get.return_value = _criar_resposta_falsa(status_code=404)
    client = OpenLibraryClient()

    with pytest.raises(ResourceNotFoundError):
        client.buscar_autor_por_chave("OL99999999A")


# ---------------------------------------------------------------------------
# 3. Testes da Subjects API (buscar_por_assunto) e erros de rede
# ---------------------------------------------------------------------------


@patch("src.api_client.requests.get")
def test_buscar_por_assunto_sucesso(mock_get):
    mock_get.return_value = _criar_resposta_falsa(
        status_code=200,
        json_data={
            "name": "Science Fiction",
            "work_count": 32000,
            "works": [
                {
                    "key": "/works/OL1W",
                    "title": "Dune",
                    "authors": [{"name": "Frank Herbert", "key": "/authors/OL79034A"}],
                    "first_publish_year": 1965,
                    "edition_count": 120,
                }
            ],
        },
    )

    client = OpenLibraryClient()
    resumo = client.buscar_por_assunto("Science Fiction")

    assert resumo.assunto == "Science Fiction"
    assert resumo.total_acervo == 32000
    assert resumo.livros[0].titulo == "Dune"


@patch("src.api_client.requests.get")
def test_erro_de_conexao_ou_timeout_lanca_api_connection_error(mock_get):
    # Simula uma queda de internet / timeout
    mock_get.side_effect = requests.Timeout("Tempo esgotado")
    client = OpenLibraryClient()

    with pytest.raises(APIConnectionError):
        client.buscar_livros("python")