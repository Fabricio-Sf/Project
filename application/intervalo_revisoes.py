from datetime import datetime, timedelta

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

    diase_efetivos = base_dias * fator
    if acertos_seguidos > 0:
        # Evita que um item difícil caia antes de 12h após um acerto
        dias_efetivos = max(0.5, dias_efetivos)

    return registrado_em + timedelta(days=dias_efetivos)
