"""Modelos de domínio da aplicação OpenLib Explorer (POO com dataclasses).
Responsável: Isaac
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


def _to_optional_int(valor: Any, exigir_positivo: bool = False) -> Optional[int]:
    """Converte um valor numérico para int ou retorna None se inválido."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    inteiro = int(valor)
    if exigir_positivo and inteiro <= 0:
        return None
    return inteiro


def _to_int(valor: Any, padrao: int = 0) -> int:
    """Converte um valor numérico para int com valor padrão em caso de falha."""
    convertido = _to_optional_int(valor)
    return convertido if convertido is not None else padrao


def _limpar_chave_autor(chave: Any) -> str:
    """Remove o prefixo '/authors/' se presente, retornando apenas o ID (ex.: 'OL23919A')."""
    texto = str(chave or "").strip()
    if texto.startswith("/authors/"):
        return texto.removeprefix("/authors/")
    return texto


@dataclass
class Livro:
    """Representa um livro retornado pelas APIs da Open Library."""

    chave: str                                               # Ex.: "/works/OL45804W"
    titulo: str
    autores: list[str] = field(default_factory=list)
    chaves_autores: list[str] = field(default_factory=list)  # Ex.: ["OL23919A"]
    ano_publicacao: Optional[int] = None
    qtd_edicoes: int = 0
    paginas_mediana: Optional[int] = None
    idiomas: list[str] = field(default_factory=list)
    tem_ebook: bool = False
    assuntos: list[str] = field(default_factory=list)

    def decada_publicacao(self) -> Optional[int]:
        """Retorna a década de publicação do livro (ex.: 1960) ou None se o ano estiver ausente."""
        if self.ano_publicacao is None:
            return None
        return (self.ano_publicacao // 10) * 10

    def autores_formatados(self, separador: str = ", ") -> str:
        """Retorna os nomes dos autores em uma única string amigável."""
        if not self.autores:
            return "Autor não informado"
        return separador.join(self.autores)

    def resumo_curto(self) -> str:
        """Retorna uma descrição curta com título, autor(es) e ano."""
        ano_str = str(self.ano_publicacao) if self.ano_publicacao is not None else "Ano N/A"
        return f"{self.titulo} — {self.autores_formatados()} ({ano_str})"

    @classmethod
    def from_search_json(cls, doc: dict[str, Any]) -> Livro:
        """Constrói um objeto Livro a partir de um item ('doc') da Search API (/search.json)."""
        chave = str(doc.get("key") or "")
        titulo = str(doc.get("title") or "Título indisponível")

        autores_raw = doc.get("author_name")
        autores = [str(a) for a in autores_raw if a] if isinstance(autores_raw, list) else []

        chaves_raw = doc.get("author_key")
        chaves_autores = (
            [_limpar_chave_autor(k) for k in chaves_raw if k]
            if isinstance(chaves_raw, list)
            else []
        )

        ano_publicacao = _to_optional_int(doc.get("first_publish_year"))
        qtd_edicoes = _to_int(doc.get("edition_count"), padrao=0)
        paginas_mediana = _to_optional_int(doc.get("number_of_pages_median"), exigir_positivo=True)

        idiomas_raw = doc.get("language")
        idiomas = [str(lang) for lang in idiomas_raw if lang] if isinstance(idiomas_raw, list) else []

        ebook_count = _to_int(doc.get("ebook_count_i"), padrao=0)
        tem_ebook = ebook_count > 0 or bool(doc.get("has_fulltext"))

        assuntos_raw = doc.get("subject")
        assuntos = [str(s) for s in assuntos_raw[:15] if s] if isinstance(assuntos_raw, list) else []

        return cls(
            chave=chave,
            titulo=titulo,
            autores=autores,
            chaves_autores=chaves_autores,
            ano_publicacao=ano_publicacao,
            qtd_edicoes=qtd_edicoes,
            paginas_mediana=paginas_mediana,
            idiomas=idiomas,
            tem_ebook=tem_ebook,
            assuntos=assuntos,
        )

    @classmethod
    def from_subject_work_json(cls, work: dict[str, Any]) -> Livro:
        """Constrói um objeto Livro a partir de um item ('work') da Subjects API (/subjects/{assunto}.json)."""
        chave = str(work.get("key") or "")
        titulo = str(work.get("title") or "Título indisponível")

        autores_raw = work.get("authors")
        autores: list[str] = []
        chaves_autores: list[str] = []
        if isinstance(autores_raw, list):
            for item in autores_raw:
                if isinstance(item, dict):
                    nome = item.get("name")
                    if nome:
                        autores.append(str(nome))
                    chave_autor = _limpar_chave_autor(item.get("key"))
                    if chave_autor:
                        chaves_autores.append(chave_autor)

        ano_publicacao = _to_optional_int(work.get("first_publish_year"))
        qtd_edicoes = _to_int(work.get("edition_count"), padrao=0)

        disponibilidade = work.get("availability")
        tem_ebook = bool(work.get("has_fulltext")) or (
            isinstance(disponibilidade, dict) and bool(disponibilidade.get("is_readable"))
        )

        assuntos_raw = work.get("subject")
        assuntos = [str(s) for s in assuntos_raw[:15] if s] if isinstance(assuntos_raw, list) else []

        return cls(
            chave=chave,
            titulo=titulo,
            autores=autores,
            chaves_autores=chaves_autores,
            ano_publicacao=ano_publicacao,
            qtd_edicoes=qtd_edicoes,
            paginas_mediana=None,
            idiomas=[],
            tem_ebook=tem_ebook,
            assuntos=assuntos,
        )


@dataclass
class Autor:
    """Representa um autor e suas obras retornados pela Authors API."""

    chave: str                                       # Ex.: "OL23919A"
    nome: str
    data_nascimento: Optional[str] = None
    data_falecimento: Optional[str] = None
    biografia: str = "Biografia indisponível."
    total_obras: int = 0
    obras: list[dict] = field(default_factory=list)  # [{"titulo": ..., "assuntos": [...]}]

    def periodo_vida(self) -> str:
        """Retorna as datas de nascimento e falecimento formatadas para exibição."""
        nasc = self.data_nascimento or "Não informado"
        if self.data_falecimento:
            return f"{nasc} – {self.data_falecimento}"
        return nasc

    def assuntos_unicos(self) -> set[str]:
        """Retorna o conjunto de assuntos distintos presentes nas obras do autor."""
        assuntos: set[str] = set()
        for obra in self.obras:
            lista_assuntos = obra.get("assuntos", [])
            if isinstance(lista_assuntos, list):
                assuntos.update(str(a) for a in lista_assuntos if a)
        return assuntos

    @staticmethod
    def normalizar_biografia(bio: Any) -> str:
        """Normaliza o campo 'bio' da Open Library, que pode vir como str ou dict."""
        if isinstance(bio, str) and bio.strip():
            return bio.strip()
        if isinstance(bio, dict):
            valor = bio.get("value")
            if isinstance(valor, str) and valor.strip():
                return valor.strip()
        return "Biografia indisponível."

    @classmethod
    def from_api_json(
        cls,
        dados_autor: dict[str, Any],
        obras_raw: Optional[list[dict[str, Any]]] = None,
        total_obras: Optional[int] = None,
    ) -> Autor:
        """Constrói um objeto Autor a partir das respostas de /authors/{key}.json e /works.json."""
        chave = _limpar_chave_autor(dados_autor.get("key"))
        nome = str(dados_autor.get("name") or "Nome não informado")

        nasc_raw = dados_autor.get("birth_date")
        data_nascimento = str(nasc_raw).strip() if isinstance(nasc_raw, str) and nasc_raw.strip() else None

        falec_raw = dados_autor.get("death_date")
        data_falecimento = str(falec_raw).strip() if isinstance(falec_raw, str) and falec_raw.strip() else None

        biografia = cls.normalizar_biografia(dados_autor.get("bio"))

        obras_formatadas: list[dict[str, Any]] = []
        if isinstance(obras_raw, list):
            for entry in obras_raw:
                if not isinstance(entry, dict):
                    continue
                titulo = str(entry.get("title") or "Título indisponível")
                subjects = entry.get("subjects")
                assuntos = [str(s) for s in subjects if s] if isinstance(subjects, list) else []
                obras_formatadas.append({"titulo": titulo, "assuntos": assuntos})

        qtd_total = total_obras if total_obras is not None else len(obras_formatadas)

        return cls(
            chave=chave,
            nome=nome,
            data_nascimento=data_nascimento,
            data_falecimento=data_falecimento,
            biografia=biografia,
            total_obras=max(0, int(qtd_total)),
            obras=obras_formatadas,
        )


@dataclass
class ResumoAssunto:
    """Representa o panorama agregado de um assunto retornado pela Subjects API."""

    assunto: str
    total_acervo: int                                # Campo work_count retornado pela Subjects API
    livros: list[Livro] = field(default_factory=list)

    def total_amostra(self) -> int:
        """Retorna a quantidade de livros efetivamente carregados na amostra."""
        return len(self.livros)

    @classmethod
    def from_subject_json(cls, data: dict[str, Any], assunto_fallback: str = "") -> ResumoAssunto:
        """Constrói um objeto ResumoAssunto a partir do JSON da Subjects API."""
        assunto = str(data.get("name") or assunto_fallback or "Assunto não informado")
        total_acervo = _to_int(data.get("work_count"), padrao=0)

        works_raw = data.get("works")
        livros = (
            [Livro.from_subject_work_json(w) for w in works_raw if isinstance(w, dict)]
            if isinstance(works_raw, list)
            else []
        )

        return cls(
            assunto=assunto,
            total_acervo=total_acervo,
            livros=livros,
        )