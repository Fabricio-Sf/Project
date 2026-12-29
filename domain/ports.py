from typing import Protocol
from domain.models import ItemEstudo

#Criando o Histórico dos materiais
class RepositorioItens(Protocol):
    def salvar(self, item: ItemEstudo) -> None: ...
    def buscar_por_id(self, item_id: str) -> None: ...
    def listar_para_revisao(self, limite: int = 10) -> list[ItemEstudo]: ...

#Prevendo funcionalidade da IA
class ConselheiroIA(Protocol):
    def sugerir_foco(self, itens: list[ItemEstudo]) -> str: ...


