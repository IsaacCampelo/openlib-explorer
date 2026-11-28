"""
Hierarquia de exceções customizadas da aplicação.
Responsável: Dev 1
"""


class OpenLibraryError(Exception):
    """Exceção base para erros relacionados à Open Library."""


class APIConnectionError(OpenLibraryError):
    """Falha de rede, timeout ou erro 5xx na API."""


class ResourceNotFoundError(OpenLibraryError):
    """Recurso ou identificador não encontrado (HTTP 404)."""


class EmptyResultsError(OpenLibraryError):
    """Consulta válida, mas sem resultados retornados."""
