"""
Hierarquia de exceções customizadas da aplicação.
Responsável: Dev 1
"""

class OpenLibraryError(Exception):
    """Exceção base para erros relacionados à Open Library."""

    def __init__(self, message: str = "Erro ao acessar a Open Library.") -> None:
        super().__init__(message)
        self.message = message


class APIConnectionError(OpenLibraryError):
    """Falha de rede, timeout ou erro 5xx na API."""

    def __init__(self, message: str = "Falha de conexão com a API.") -> None:
        super().__init__(message)


class ResourceNotFoundError(OpenLibraryError):
    """Recurso ou identificador não encontrado (HTTP 404)."""

    def __init__(self, message: str = "Recurso não encontrado.") -> None:
        super().__init__(message)


class EmptyResultsError(OpenLibraryError):
    """Consulta válida, mas sem resultados retornados."""

    def __init__(self, message: str = "Consulta válida, mas sem resultados.") -> None:
        super().__init__(message)

