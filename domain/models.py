from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from enum import Enum
import uuid

class EstadoItem(str, Enum):
    PENDENTE = "PENDENTE"
    REVISANDO = "REVISANDO"
    DOMINADO = "DOMINADO"

#Criando um molde, O Material de estudo
@dataclass
class ItemEstudo:
    id: str
    topico: str
    enunciado: str
    estado: EstadoItem = EstadoItem.PENDENTE
    acerto_seguidos: int = 0
    erros_total: int = 0
    atualizado_em: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def registrar_tentativa(self, acertou: bool, tempo_seg: float) -> None:
        if tempo_seg < 0:
            raise ValueError("O tempo não pde ser negativo")

        self.atualizado_em = datetime.now(timezone.utc)

        if acertou:
            self.acerto_seguidos += 1
            self.estado = (EstadoItem.DOMINADO if self.acerto_seguidos >= 3 else EstadoItem.REVISANDO)

        else: 
            self.erros_total += 1
            self.acerto_seguidos = 0
            self.estado = EstadoItem.REVISANDO
 
@dataclass(frozen=True)
class Topico:
    id: uuid.UUID
    area: str
    nome: str
    criado_em: datetime

    def __post__init__():
        area = area.strip()
        nome = nome.strip()
        if id is not uuid:
            TypeError("Id requer formato uuid")


def mudar_Nome_Topico( topico: Topico, nome):
    Topico_antigo = topico

    Topico_novo = replace(Topico_antigo, nome=nome)

    return Topico_novo
