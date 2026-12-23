from dataclasses import dataclass
from domain.models import ItemEstudo
from domain.ports import RepositorioItens


class ItemNaoEncontradoError(LookupError):
    """Lançada quando uma tentativa referencia um item inexistente."""

#Limita o que pode ser enviado ou modificado para o Banco de Dados
@dataclass(frozen=True)
class RegistrarTentativaInput:
    item_id: str
    acertou: bool
    tempo_seg: float

#Limita o que o Banco pode devolver
@dataclass(frozen=True)
class RegistrarTentativaOutput:
    item: ItemEstudo
    dominou_agora: bool

#Objeto que registra o item no banco de Dados
class RegistrarTentativaUseCase:
    def __init__(self, repo: RepositorioItens) -> None:
        self._repo = repo

    def executar(self, dados: RegistrarTentativaInput) -> RegistrarTentativaOutput:
        item = self._repo.buscar_por_id(dados.item_id)
        if item is None:
            raise ItemNaoEncontradoError(f"Item não encontrado: {dados.item_id}")

        acertos_antes = item.acertos_seguidos
        item.registrar_tentativa(acertou=dados.acertou, tempo_seg=dados.tempo_seg)
        self._repo.salvar(item)

        dominou_agora = acertos_antes < 3 and item.acertos_seguidos >= 3
        return RegistrarTentativaOutput(item=item, dominou_agora=dominou_agora)