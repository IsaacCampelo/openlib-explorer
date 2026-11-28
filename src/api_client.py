"""
Cliente HTTP para consumo das APIs públicas da Open Library:
- Search API (/search.json)
- Authors API (/authors/{key}.json e /authors/{key}/works.json)
- Subjects API (/subjects/{assunto}.json)

Responsável: Dev 1
"""

import requests

from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    ResourceNotFoundError,
)
from src.models import Autor, Livro, ResumoAssunto


class OpenLibraryClient:
    BASE_URL = "https://openlibrary.org"
    TIMEOUT = 10

    def __init__(self, user_agent: str = "OpenLibExplorer-UFC-TPCD/1.0 (contato@alu.ufc.br)") -> None:
        self.headers = {"User-Agent": user_agent}

    def buscar_livros(self, termo: str, campo: str = "q", limite: int = 50) -> list[Livro]:
        """
        Usa a Search API (/search.json).
        `campo` pode ser 'q', 'title' ou 'author'.
        """
        # TODO (Dev 1): Implementar requisição GET com timeout=self.TIMEOUT,
        # tratar erros de conexão/HTTP (APIConnectionError, ResourceNotFoundError),
        # levantar EmptyResultsError se docs estiver vazio e converter para list[Livro].
        raise NotImplementedError("Dev 1: implementar buscar_livros")

    def buscar_autor_por_chave(self, author_key: str, limite_obras: int = 50) -> Autor:
        """
        Usa a Authors API (/authors/{key}.json e /authors/{key}/works.json).
        Atenção: o campo 'bio' pode vir como str ou como dict {'type': ..., 'value': ...}.
        """
        # TODO (Dev 1): Implementar consumo dos endpoints de autor e obras,
        # normalizar o campo 'bio' e retornar um objeto Autor.
        raise NotImplementedError("Dev 1: implementar buscar_autor_por_chave")

    def buscar_por_assunto(self, assunto: str, limite: int = 50) -> ResumoAssunto:
        """
        Usa a Subjects API (/subjects/{assunto}.json).
        Atenção: normalizar o assunto para minúsculas com underline (ex: 'science_fiction').
        """
        # TODO (Dev 1): Implementar consumo da Subjects API e retornar ResumoAssunto.
        raise NotImplementedError("Dev 1: implementar buscar_por_assunto")
