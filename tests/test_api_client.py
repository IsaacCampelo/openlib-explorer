"""
Testes unitários do cliente da Open Library usando unittest.mock (sem depender de internet).
Responsável: Dev 5
"""

from unittest.mock import MagicMock, patch

import pytest

from src.api_client import OpenLibraryClient


@pytest.mark.skip(reason="Habilitar após Dev 1 implementar OpenLibraryClient.buscar_livros")
@patch("src.api_client.requests.get")
def test_buscar_livros_sucesso(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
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
    }
    mock_get.return_value = mock_response

    client = OpenLibraryClient()
    livros = client.buscar_livros("Fantastic Mr. Fox")

    assert len(livros) == 1
    assert livros[0].titulo == "Fantastic Mr. Fox"
