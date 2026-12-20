import pytest
from domain.models import EstadoItem, ItemEstudo

def test_erro_reseta_sequecia_e_vai_para_revisando():
    item = ItemEstudo(id="1", topico="Física", enunciado="Cinemática")
    item.registrar_tentativa(acertou=True, tempo_seg=20)
    item.registrar_tentativa(acertou=False, tempo_seg=45)

    assert item.acerto_seguidos == 0
    assert item.erros_total == 1
    assert item.estado == EstadoItem.REVISANDO

def test_tempo_negativo_lanca_erro():
    item = ItemEstudo(id="2", topico="Matemática", enunciado="Combinatória")
    with pytest.raises(ValueError):
        item.registrar_tentativa(acertou=True, tempo_seg=-1)