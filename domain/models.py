from dataclasses import dataclass, field, replace
from datetime import datetime, timezone, timedelta
from enum import Enum
import uuid
import math


INTERVALOS_BASE_DIAS: dict[int, float] = {
    0: 0.25,  # 6h após erro
    1: 1.0,
    2: 3.0,
    3: 7.0,
    4: 14.0,
}
INTERVALO_MAXIMO_DIAS = 30.0

FATOR_DIFICULDADE: dict[int, float] = {
    1: 1.30,
    2: 1.15,
    3: 1.00,
    4: 0.80,
    5: 0.65,
}

class EstadoItem(str, Enum):
    PENDENTE = "PENDENTE"
    REVISANDO = "REVISANDO"
    DOMINADO = "DOMINADO"

# Cria o molde do Topico
@dataclass(frozen=True)
class Topico:
    id: uuid.UUID
    area: str
    nome: str
    criado_em: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.id, uuid.UUID):
            raise TypeError("id deve ser uma instância de uuid.UUID")

        area_limpa = self.area.strip()
        nome_limpo = self.nome.strip()

        if not area_limpa:
            raise ValueError("area não pode ser vazia")
        if not nome_limpo:
            raise ValueError("nome não pode ser vazio")

        object.__setattr__(self, "area", area_limpa)
        object.__setattr__(self, "nome", nome_limpo)


# Cria mo model da Tentativa
@dataclass(frozen=True)
class Tentativa:
    id: uuid.UUID
    item_id: uuid.UUID
    acertou: bool
    tempo_seg: float
    registrado_em: datetime
    observacao: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, uuid.UUID):
            raise TypeError("id deve ser uma instância de uuid.UUID")
        if not isinstance(self.item_id, uuid.UUID):
            raise TypeError("item_id deve ser uma instância de uuid.UUID")

        if isinstance(self.tempo_seg, bool) or not isinstance(self.tempo_seg, (int, float)):
            raise TypeError("tempo_seg deve ser numérico")
        if not math.isfinite(self.tempo_seg) or self.tempo_seg < 0:
            raise ValueError("tempo_seg deve ser finito e não-negativo")

        if self.observacao is not None:
            obs_limpa = self.observacao.strip()
            object.__setattr__(self, "observacao", obs_limpa or None)
# Criando um molde, O Material de estudo
@dataclass
class ItemEstudo:
    id: uuid.UUID
    topico: Topico
    enunciado: str
    dificuldade_base: int = 3
    estado: EstadoItem = EstadoItem.PENDENTE
    acerto_seguidos: int = 0
    erros_total: int = 0
    atualizado_em: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    proxima_revisao_em: datetime | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, uuid.UUID):
            raise TypeError("id deve ser uma instância de uuid.UUID")
        if not isinstance(self.topico, Topico):
            raise TypeError("topico deve ser uma instância de Topico")

        enunciado_limpo = self.enunciado.strip()
        if not enunciado_limpo:
            raise ValueError("enunciado não pode ser vazio")
        self.enunciado = enunciado_limpo

        if isinstance(self.dificuldade_base, bool) or self.dificuldade_base not in FATOR_DIFICULDADE:
            raise ValueError("dificuldade_base deve estar entre 1 e 5")
        if self.acerto_seguidos < 0 or self.erros_total < 0:
            raise ValueError("contadores não podem ser negativos")
        if self.estado == EstadoItem.PENDENTE and (self.acerto_seguidos != 0 or self.erros_total != 0):
            raise ValueError("item PENDENTE não pode ter acertos ou erros registrados")
        

# Função que registra uma Tentativa
    def registrar_tentativa(self, tentativa: Tentativa, meta_acertos: int = 3) -> None:
        if not isinstance(tentativa, Tentativa):
            raise TypeError("tentativa deve ser uma instância de Tentativa")
        if tentativa.item_id != self.id:
            raise ValueError("tentativa.item_id não corresponde ao id deste ItemEstudo")
        if meta_acertos < 1:
            raise ValueError("meta_acertos deve ser pelo menos 1")

        self.atualizado_em = tentativa.registrado_em

        if tentativa.acertou:
            self.acerto_seguidos += 1
            self.estado = (
                EstadoItem.DOMINADO
                if self.acerto_seguidos >= meta_acertos
                else EstadoItem.REVISANDO
            )
        else:
            self.erros_total += 1
            self.acerto_seguidos = 0
            self.estado = EstadoItem.REVISANDO

        self.proxima_revisao_em = calcular_proxima_revisao(
            registrado_em=tentativa.registrado_em,
            acertos_seguidos=self.acerto_seguidos,
            dificuldade_base=self.dificuldade_base,
        )
# Função que calcula a proxima resisao

def calcular_proxima_revisao(
        *,
        registrado_em: datetime,
        acertos_seguidos: int,
        dificuldade_base: int,
    )  -> datetime:
        if acertos_seguidos < 0:
            raise ValueError("acertos_seguidos não pode ser negativo")
        if dificuldade_base not in FATOR_DIFICULDADE:
            raise ValueError("dificuldade_base deve estar entre 1 e 5")

        base_dias = INTERVALOS_BASE_DIAS.get(acertos_seguidos, INTERVALO_MAXIMO_DIAS)
        fator = FATOR_DIFICULDADE[dificuldade_base]

        dias_efetivos = base_dias * fator
        if acertos_seguidos > 0:
            # Evita que um item difícil caia antes de 12h após um acerto
            dias_efetivos = max(0.5, dias_efetivos)

        return registrado_em + timedelta(days=dias_efetivos)
