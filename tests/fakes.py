import pytest
from application.registrar_tentativa import (
    ItemNaoEncontradoError,
    RegistrarTentativaInput,
    RegistrarTentativaUseCase,
)
from domain.models import EstadoItem, ItemEstudo

#Objeto intermediário, de teste, entre o corpo e o Banco de Dados 
class RepositorioMemoria:
    def __init__(self, itens_iniciais: list[ItemEstudo] | None = None) -> None:
        self._itens: dict[str, ItemEstudo] = {
            item.id: item for item in (itens_iniciais or [])
        }

    def salvar(self, item: ItemEstudo) -> None:
        self._itens[item.id] = item

    def buscar_por_id(self, item_id: str) -> ItemEstudo | None:
        return self._itens.get(item_id)

    def listar_para_revisao(self, limite: int = 10) -> list[ItemEstudo]:
        pendentes = [
            item for item in self._itens.values() if item.estado != EstadoItem.DOMINADA
        ]
        return pendentes[:limite]

#Função que testa o fluxo do material
def test_fluxo_completo_ate_dominar_item():
    item = ItemEstudo(id="q-1", topico="Física", enunciado="Leis de Newton")
    repo = RepositorioMemoria([item])
    caso_de_uso = RegistrarTentativaUseCase(repo)

    for _ in range(2):
        saida = caso_de_uso.executar(
            RegistrarTentativaInput(item_id="q-1", acertou=True, tempo_seg=30.0)
        )
        assert saida.dominou_agora is False
        assert saida.item.estado == EstadoItem.REVISANDO

    saida_final = caso_de_uso.executar(
        RegistrarTentativaInput(item_id="q-1", acertou=True, tempo_seg=25.0)
    )
    assert saida_final.dominou_agora is True
    assert saida_final.item.estado == EstadoItem.DOMINADA
    assert repo.listar_para_revisao() == []

#Função para testa o tratamento de inexistencia de material
def test_item_inexistente_levanta_erro():
    repo = RepositorioMemoria()
    caso_de_uso = RegistrarTentativaUseCase(repo)

    with pytest.raises(ItemNaoEncontradoError):
        caso_de_uso.executar(
            RegistrarTentativaInput(item_id="nao-existe", acertou=False, tempo_seg=10.0)
        )