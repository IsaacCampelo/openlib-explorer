"""
Modelos de domínio da aplicação (POO com dataclasses).
Responsável: Dev 1
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Livro:
    chave: str                                  # Ex: "/works/OL45804W"
    titulo: str
    autores: list[str] = field(default_factory=list)
    chaves_autores: list[str] = field(default_factory=list)  # Ex: ["OL23919A"]
    ano_publicacao: Optional[int] = None
    qtd_edicoes: int = 0
    paginas_mediana: Optional[int] = None
    idiomas: list[str] = field(default_factory=list)
    tem_ebook: bool = False
    assuntos: list[str] = field(default_factory=list)

    def decada_publicacao(self) -> Optional[int]:
        """Retorna a década de publicação do livro ou None se o ano estiver ausente."""
        return (self.ano_publicacao // 10) * 10 if self.ano_publicacao is not None else None


@dataclass
class Autor:
    chave: str                                  # Ex: "OL23919A"
    nome: str
    data_nascimento: Optional[str] = None
    data_falecimento: Optional[str] = None
    biografia: str = "Biografia indisponível."
    total_obras: int = 0
    obras: list[dict] = field(default_factory=list)  # [{"titulo": ..., "assuntos": [...]}]


@dataclass
class ResumoAssunto:
    assunto: str
    total_acervo: int                           # Campo work_count retornado pela Subjects API
    livros: list[Livro] = field(default_factory=list)
