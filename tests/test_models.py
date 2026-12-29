from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import pytest

from domain.models import (
    EstadoItem,
    ItemEstudo,
    Tentativa,
    Topico,
    calcular_proxima_revisao,
)


def _criar_topico(agora: datetime, nome: str = "Mecânica") -> Topico:
    return Topico(id=uuid4(), area="Exatas", nome=nome, criado_em=agora)


def _criar_item(agora: datetime, dificuldade_base: int = 3) -> ItemEstudo:
    return ItemEstudo(
        id=uuid4(),
        topico=_criar_topico(agora),
        enunciado="Leis de Newton",
        dificuldade_base=dificuldade_base,
    )


def test_topico_rejeita_mutacao_direta_e_campos_invalidos():
    agora = datetime(2026, 12, 27, tzinfo=timezone.utc)
    topico = _criar_topico(agora, nome="  Óptica  ")

    assert topico.nome == "Óptica"
    with pytest.raises(FrozenInstanceError):
        topico.nome = "Física"  # type: ignore[misc]

    with pytest.raises(TypeError):
        Topico(id="123", area="Exatas", nome="Óptica", criado_em=agora)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        Topico(id=uuid4(), area="   ", nome="Óptica", criado_em=agora)


@pytest.mark.parametrize("tempo_invalido", [-1.0, float("nan"), float("inf"), float("-inf")])
def test_tentativa_rejeita_tempo_invalido(tempo_invalido: float):
    agora = datetime(2026, 12, 27, tzinfo=timezone.utc)

    with pytest.raises(ValueError):
        Tentativa(
            id=uuid4(),
            item_id=uuid4(),
            acertou=True,
            tempo_seg=tempo_invalido,
            registrado_em=agora,
        )


def test_tentativa_rejeita_bool_e_normaliza_observacao():
    agora = datetime(2026, 12, 27, tzinfo=timezone.utc)

    with pytest.raises(TypeError):
        Tentativa(
            id=uuid4(),
            item_id=uuid4(),
            acertou=True,
            tempo_seg=True,  # type: ignore[arg-type]
            registrado_em=agora,
        )

    tentativa = Tentativa(
        id=uuid4(),
        item_id=uuid4(),
        acertou=True,
        tempo_seg=12.5,
        registrado_em=agora,
        observacao="   ",
    )
    assert tentativa.observacao is None


def test_registrar_tentativa_de_outro_item_falha_sem_mutar_estado():
    agora = datetime(2026, 12, 27, tzinfo=timezone.utc)
    item = _criar_item(agora)
    tentativa_de_outro_item = Tentativa(
        id=uuid4(),
        item_id=uuid4(),
        acertou=False,
        tempo_seg=40.0,
        registrado_em=agora,
    )

    with pytest.raises(ValueError, match="item_id"):
        item.registrar_tentativa(tentativa_de_outro_item)

    assert item.estado == EstadoItem.PENDENTE
    assert item.erros_total == 0
    assert item.acerto_seguidos == 0
    assert item.proxima_revisao_em is None


def test_ciclo_revisando_dominado_e_reabertura_por_erro():
    base = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
    item = _criar_item(base, dificuldade_base=3)

    for i in range(2):
        item.registrar_tentativa(
            Tentativa(
                id=uuid4(),
                item_id=item.id,
                acertou=True,
                tempo_seg=25.0,
                registrado_em=base + timedelta(minutes=i),
            )
        )
        assert item.estado == EstadoItem.REVISANDO
        assert item.proxima_revisao_em is not None
        assert item.proxima_revisao_em > base + timedelta(minutes=i)

    # 3º acerto consecutivo -> DOMINADO
    terceiro = base + timedelta(minutes=2)
    item.registrar_tentativa(
        Tentativa(
            id=uuid4(),
            item_id=item.id,
            acertou=True,
            tempo_seg=20.0,
            registrado_em=terceiro,
        )
    )
    assert item.estado == EstadoItem.DOMINADO
    assert item.acerto_seguidos == 3

    # 1 erro após DOMINADO -> volta para REVISANDO e zera sequência
    erro = base + timedelta(minutes=3)
    item.registrar_tentativa(
        Tentativa(
            id=uuid4(),
            item_id=item.id,
            acertou=False,
            tempo_seg=45.0,
            registrado_em=erro,
        )
    )
    assert item.estado == EstadoItem.REVISANDO
    assert item.acerto_seguidos == 0
    assert item.erros_total == 1
    assert item.atualizado_em == erro


def test_calcular_proxima_revisao_e_deterministico_e_respeita_dificuldade():
    base = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
    t_facil = calcular_proxima_revisao(
        registrado_em=base, acertos_seguidos=2, dificuldade_base=1
    )
    t_dificil = calcular_proxima_revisao(
        registrado_em=base, acertos_seguidos=2, dificuldade_base=5
    )

    assert t_dificil < t_facil
    assert t_facil - base == timedelta(days=3 * 1.30)

    with pytest.raises(ValueError):
        calcular_proxima_revisao(
            registrado_em=base, acertos_seguidos=-1, dificuldade_base=3
        )
    with pytest.raises(ValueError):
        calcular_proxima_revisao(
            registrado_em=base, acertos_seguidos=1, dificuldade_base=6
        )