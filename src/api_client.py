"""Cliente HTTP para consumo das APIs públicas da Open Library:
- Search API (/search.json)
- Authors API (/authors/{key}.json e /authors/{key}/works.json)
- Subjects API (/subjects/{assunto}.json)

Responsável: Dev 1
"""

from __future__ import annotations

import re
from typing import Any, Optional
from urllib.parse import quote

import requests

from src.exceptions import (
    APIConnectionError,
    EmptyResultsError,
    ResourceNotFoundError,
)
from src.models import Autor, Livro, ResumoAssunto


class OpenLibraryClient:
    """Cliente responsável por consultar e converter dados da Open Library."""

    BASE_URL = "https://openlibrary.org"
    TIMEOUT = 10
    CAMPOS_BUSCA_VALIDOS = {"q", "title", "author"}

    def __init__(
        self,
        user_agent: str = "OpenLibExplorer-UFC-TPCD/1.0 (contato@alu.ufc.br)",
    ) -> None:
        self.headers = {"User-Agent": user_agent}

    def _fazer_requisicao(
        self,
        endpoint: str,
        params: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Executa uma requisição GET e traduz erros HTTP/rede para exceções do domínio."""
        url = f"{self.BASE_URL}{endpoint}"

        try:
            response = requests.get(
                url,
                params=params,
                headers=self.headers,
                timeout=self.TIMEOUT,
            )
        except requests.Timeout as exc:
            raise APIConnectionError(
                "Tempo limite esgotado ao consultar a Open Library."
            ) from exc
        except requests.RequestException as exc:
            raise APIConnectionError(
                "Falha de conexão com a Open Library."
            ) from exc

        if response.status_code == 404:
            raise ResourceNotFoundError(
                f"Recurso não encontrado na Open Library ({endpoint})."
            )

        if response.status_code >= 500:
            raise APIConnectionError(
                f"Erro interno no servidor da Open Library (HTTP {response.status_code})."
            )

        if response.status_code >= 400:
            raise APIConnectionError(
                f"Erro na requisição à Open Library (HTTP {response.status_code})."
            )

        try:
            data = response.json()
        except ValueError as exc:
            raise APIConnectionError(
                "Resposta inválida (JSON malformado) da Open Library."
            ) from exc

        if not isinstance(data, dict):
            raise APIConnectionError(
                "Formato inesperado na resposta da Open Library."
            )

        return data

    @staticmethod
    def _normalizar_assunto(assunto: str) -> str:
        """Normaliza o assunto para minúsculas com underline (ex.: 'Science Fiction' -> 'science_fiction')."""
        texto = assunto.strip().lower()
        return re.sub(r"[\s\-]+", "_", texto).strip("_")

    def buscar_livros(
        self,
        termo: str,
        campo: str = "q",
        limite: int = 50,
    ) -> list[Livro]:
        """Consulta a Search API (/search.json).

        Args:
            termo: Texto a ser buscado.
            campo: Campo de pesquisa ('q', 'title' ou 'author').
            limite: Quantidade máxima de resultados retornados.
        """
        termo_limpo = termo.strip()
        if not termo_limpo:
            raise EmptyResultsError("Informe um termo para pesquisar livros.")

        if campo not in self.CAMPOS_BUSCA_VALIDOS:
            raise ValueError(
                f"Campo de busca inválido: '{campo}'. Use um de {sorted(self.CAMPOS_BUSCA_VALIDOS)}."
            )

        params = {
            campo: termo_limpo,
            "limit": max(1, int(limite)),
        }
        data = self._fazer_requisicao("/search.json", params=params)
        docs = data.get("docs")

        if not isinstance(docs, list) or not docs:
            raise EmptyResultsError(
                f"Nenhum livro encontrado para '{termo_limpo}'."
            )

        livros = [
            Livro.from_search_json(doc)
            for doc in docs
            if isinstance(doc, dict)
        ]

        if not livros:
            raise EmptyResultsError(
                f"Nenhum livro válido encontrado para '{termo_limpo}'."
            )

        return livros

    def buscar_autor_por_chave(
        self,
        author_key: str,
        limite_obras: int = 50,
    ) -> Autor:
        """Consulta a Authors API (/authors/{key}.json e /authors/{key}/works.json).

        A normalização do campo 'bio' (str ou dict) é tratada em Autor.from_api_json.
        """
        chave_limpa = author_key.strip().removeprefix("/authors/").strip("/")
        if not chave_limpa:
            raise ResourceNotFoundError("Identificador de autor não informado.")

        chave_url = quote(chave_limpa, safe="")
        dados_autor = self._fazer_requisicao(f"/authors/{chave_url}.json")

        if dados_autor.get("error"):
            raise ResourceNotFoundError(
                f"Autor '{chave_limpa}' não encontrado na Open Library."
            )

        dados_obras = self._fazer_requisicao(
            f"/authors/{chave_url}/works.json",
            params={"limit": max(1, int(limite_obras))},
        )
        entries = dados_obras.get("entries")
        obras_raw = entries if isinstance(entries, list) else []

        size_raw = dados_obras.get("size")
        total_obras = (
            int(size_raw)
            if isinstance(size_raw, int) and not isinstance(size_raw, bool)
            else None
        )

        return Autor.from_api_json(
            dados_autor=dados_autor,
            obras_raw=obras_raw,
            total_obras=total_obras,
        )

    def buscar_por_assunto(
        self,
        assunto: str,
        limite: int = 50,
    ) -> ResumoAssunto:
        """Consulta a Subjects API (/subjects/{assunto}.json)."""
        assunto_normalizado = self._normalizar_assunto(assunto)
        if not assunto_normalizado:
            raise EmptyResultsError("Informe um assunto válido para pesquisa.")

        assunto_url = quote(assunto_normalizado, safe="")
        data = self._fazer_requisicao(
            f"/subjects/{assunto_url}.json",
            params={"limit": max(1, int(limite))},
        )

        resumo = ResumoAssunto.from_subject_json(
            data=data,
            assunto_fallback=assunto_normalizado,
        )

        if not resumo.livros:
            raise EmptyResultsError(
                f"Nenhuma obra encontrada para o assunto '{assunto_normalizado}'."
            )

        return resumo