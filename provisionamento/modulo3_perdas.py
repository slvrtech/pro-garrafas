"""
Módulo 3 — Cálculo de garrafas perdidas no dia de produção.

Regra de negócio:
    1. garrafas perdidas = garrafas provisionadas (total do dia, Módulo 2)
                            - garrafas produzidas (caixas × garrafas por caixa)
                            - garrafas retornadas / GR-Volta (se houver)
    2. Total do ÚLTIMO lote (quando o provisionamento tem mais de um lote):
         a) primeiro acha-se o valor utilizado do último lote:
              valor utilizado = garrafas produzidas - garrafas do PRIMEIRO lote
         b) depois somam-se as garrafas perdidas:
              total do último lote = valor utilizado + garrafas perdidas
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
    # Informados apenas quando se quer o total do último lote
    garrafas_primeiro_lote: Optional[int] = None
    valor_utilizado_ultimo_lote: Optional[int] = None
    total_ultimo_lote: Optional[int] = None

    @property
    def inconsistente(self) -> bool:
        """True quando o resultado é negativo — sinal de que algum dos
        valores informados está incorreto."""
        return self.garrafas_perdidas < 0 or (
            self.valor_utilizado_ultimo_lote is not None
            and self.valor_utilizado_ultimo_lote < 0
        )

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
            linhas.append(f"Garrafas do 1º lote: {self.garrafas_primeiro_lote}")
            linhas.append(
                f"Valor utilizado do último lote (produzidas - 1º lote): "
                f"{self.valor_utilizado_ultimo_lote}"
            )
            linhas.append(
                f"Total do último lote (+ perdidas): {self.total_ultimo_lote}"
            )
            linhas.append("(O 1º lote não tem perda e permanece inalterado.)")
        if self.inconsistente:
            linhas.append(
                "AVISO: há resultado negativo — confira os valores informados "
                "(garrafas produzidas, GR-Volta e garrafas do 1º lote)."
            )
        return "\n".join(linhas)


def calcular_garrafas_perdidas(
    codigo_formato: str,
    caixas_produzidas: int,
    garrafas_provisionadas: int,
    gr_volta: int = 0,
    garrafas_primeiro_lote: Optional[int] = None,
) -> ResultadoPerdas:
    """Calcula as garrafas perdidas e, se informado, o total do último lote.

    Args:
        codigo_formato: chave do formato em `constantes.FORMATOS`.
        caixas_produzidas: caixas efetivamente produzidas no dia (>= 0).
        garrafas_provisionadas: TOTAL de garrafas provisionadas para a
            linha no dia (soma de todos os lotes, Módulo 2) (>= 0).
        gr_volta: garrafas retornadas no dia, se houver (0 se não houver).
        garrafas_primeiro_lote: garrafas provisionadas no PRIMEIRO lote
            (Módulo 2). Informe apenas se o provisionamento teve mais
            de um lote. Com ele acha-se o valor utilizado do último lote
            (produzidas - 1º lote) e, somando as garrafas perdidas, o
            total do último lote. O primeiro lote não recebe perdas.

    Raises:
        ValueError: se o formato não existir ou algum valor for negativo.
    """
    if caixas_produzidas < 0:
        raise ValueError("A quantidade de caixas produzidas não pode ser negativa.")
    if garrafas_provisionadas < 0:
        raise ValueError("A quantidade de garrafas provisionadas não pode ser negativa.")
    if gr_volta < 0:
        raise ValueError("O GR-Volta (garrafas retornadas no dia) não pode ser negativo.")
    if garrafas_primeiro_lote is not None and garrafas_primeiro_lote < 0:
        raise ValueError("A quantidade de garrafas do primeiro lote não pode ser negativa.")

    formato = obter_formato(codigo_formato)

    garrafas_produzidas = caixas_produzidas * formato.unidades_por_caixa
    garrafas_perdidas = garrafas_provisionadas - garrafas_produzidas - gr_volta

    valor_utilizado_ultimo_lote = None
    total_ultimo_lote = None
    if garrafas_primeiro_lote is not None:
        valor_utilizado_ultimo_lote = garrafas_produzidas - garrafas_primeiro_lote
        total_ultimo_lote = valor_utilizado_ultimo_lote + garrafas_perdidas

    return ResultadoPerdas(
        formato=formato,
        caixas_produzidas=caixas_produzidas,
        garrafas_produzidas=garrafas_produzidas,
        garrafas_provisionadas=garrafas_provisionadas,
        gr_volta=gr_volta,
        garrafas_perdidas=garrafas_perdidas,
        garrafas_primeiro_lote=garrafas_primeiro_lote,
        valor_utilizado_ultimo_lote=valor_utilizado_ultimo_lote,
        total_ultimo_lote=total_ultimo_lote,
    )


if __name__ == "__main__":
    # Exemplo: total provisionado 12.272; 1º lote 7.281
    r = calcular_garrafas_perdidas(
        "1000ml",
        caixas_produzidas=1900,
        garrafas_provisionadas=12272,
        gr_volta=50,
        garrafas_primeiro_lote=7281,
    )
    print(r.resumo())
