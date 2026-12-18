"""
Módulo 3 — Cálculo de garrafas perdidas no dia de produção.

Regra de negócio:
    1. garrafas perdidas = garrafas provisionadas (total do dia, Módulo 2)
                            - garrafas produzidas (caixas × garrafas por caixa)
                            - garrafas retornadas / GR-Volta (se houver)
    2. As garrafas perdidas são SOMADAS à quantidade de garrafas do
       ÚLTIMO lote, resultando no valor total do último lote:
           total do último lote = garrafas do último lote + garrafas perdidas
    3. O PRIMEIRO lote não tem perda: sua quantidade permanece inalterada.

"Garrafas perdidas" representa o que foi provisionado mas não virou
caixa nem retornou — ou seja, garrafas quebradas ou jogadas fora.
"""

from dataclasses import dataclass
from typing import Optional

from constantes import FormatoGarrafa, obter_formato


@dataclass(frozen=True)
class ResultadoPerdas:
    """Resultado detalhado do cálculo de garrafas perdidas."""

    formato: FormatoGarrafa
    caixas_produzidas: int
    garrafas_produzidas: int
    garrafas_provisionadas: int
    gr_volta: int
    garrafas_perdidas: int
    # Informado apenas quando se quer o total do último lote
    garrafas_ultimo_lote: Optional[int] = None
    total_ultimo_lote: Optional[int] = None

    @property
    def inconsistente(self) -> bool:
        """True quando o resultado é negativo — sinal de que algum dos
        valores informados está incorreto."""
        return self.garrafas_perdidas < 0

    def resumo(self) -> str:
        linhas = [
            f"Formato: {self.formato.nome}",
            f"Caixas produzidas: {self.caixas_produzidas}",
            f"Garrafas por caixa: {self.formato.unidades_por_caixa}",
            f"Garrafas produzidas (caixas × un./caixa): {self.garrafas_produzidas}",
            f"Garrafas provisionadas (total): {self.garrafas_provisionadas}",
            f"GR-Volta (garrafas retornadas no dia): {self.gr_volta}",
            f"Garrafas perdidas (quebradas/jogadas fora): {self.garrafas_perdidas}",
        ]
        if self.total_ultimo_lote is not None:
            linhas.append(f"Garrafas do último lote: {self.garrafas_ultimo_lote}")
            linhas.append(
                f"Total do último lote (+ perdidas): {self.total_ultimo_lote}"
            )
            linhas.append("(O 1º lote não tem perda e permanece inalterado.)")
        if self.inconsistente:
            linhas.append(
                "AVISO: resultado negativo — a soma de garrafas produzidas "
                "e GR-Volta é maior do que o provisionado. "
                "Confira os valores informados."
            )
        return "\n".join(linhas)


def calcular_garrafas_perdidas(
    codigo_formato: str,
    caixas_produzidas: int,
    garrafas_provisionadas: int,
    gr_volta: int = 0,
    garrafas_ultimo_lote: Optional[int] = None,
) -> ResultadoPerdas:
    """Calcula as garrafas perdidas e, se informado, o total do último lote.

    Args:
        codigo_formato: chave do formato em `constantes.FORMATOS`.
        caixas_produzidas: caixas efetivamente produzidas no dia (>= 0).
        garrafas_provisionadas: TOTAL de garrafas provisionadas para a
            linha no dia (soma de todos os lotes, Módulo 2) (>= 0).
        gr_volta: garrafas retornadas no dia, se houver (0 se não houver).
        garrafas_ultimo_lote: garrafas provisionadas no ÚLTIMO lote
            (Módulo 2). Se informado, as garrafas perdidas são somadas
            a ele para obter o total do último lote. O primeiro lote
            não recebe perdas.

    Raises:
        ValueError: se o formato não existir ou algum valor for negativo.
    """
    if caixas_produzidas < 0:
        raise ValueError("A quantidade de caixas produzidas não pode ser negativa.")
    if garrafas_provisionadas < 0:
        raise ValueError("A quantidade de garrafas provisionadas não pode ser negativa.")
    if gr_volta < 0:
        raise ValueError("O GR-Volta (garrafas retornadas no dia) não pode ser negativo.")
    if garrafas_ultimo_lote is not None and garrafas_ultimo_lote < 0:
        raise ValueError("A quantidade de garrafas do último lote não pode ser negativa.")

    formato = obter_formato(codigo_formato)

    garrafas_produzidas = caixas_produzidas * formato.unidades_por_caixa
    garrafas_perdidas = garrafas_provisionadas - garrafas_produzidas - gr_volta

    total_ultimo_lote = (
        None if garrafas_ultimo_lote is None else garrafas_ultimo_lote + garrafas_perdidas
    )

    return ResultadoPerdas(
        formato=formato,
        caixas_produzidas=caixas_produzidas,
        garrafas_produzidas=garrafas_produzidas,
        garrafas_provisionadas=garrafas_provisionadas,
        gr_volta=gr_volta,
        garrafas_perdidas=garrafas_perdidas,
        garrafas_ultimo_lote=garrafas_ultimo_lote,
        total_ultimo_lote=total_ultimo_lote,
    )


if __name__ == "__main__":
    # Exemplo: total provisionado 13.357; último lote 6.076
    r = calcular_garrafas_perdidas(
        "1000ml",
        caixas_produzidas=2100,
        garrafas_provisionadas=13357,
        gr_volta=50,
        garrafas_ultimo_lote=6076,
    )
    print(r.resumo())
