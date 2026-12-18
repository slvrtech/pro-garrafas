"""
Programa de Provisionamento e Uso de Garrafas e Caixas
=======================================================

Ponto de entrada em linha de comando. Cada módulo de cálculo do negócio
vive em seu próprio arquivo (ex.: `modulo1_dep.py`) e é conectado aqui
por um item de menu — isso mantém o programa fácil de estender conforme
novos módulos forem sendo adicionados.

Uso:
    python main.py
"""

from constantes import FORMATOS
from modulo1_dep import calcular_r_dep
from modulo2_provisionamento import calcular_garrafas_provisionadas_por_lotes, LotePalete
from modulo3_perdas import calcular_garrafas_perdidas


def escolher_formato() -> str:
    print("\nFormatos de garrafa disponíveis:")
    codigos = list(FORMATOS.keys())
    for i, codigo in enumerate(codigos, start=1):
        f = FORMATOS[codigo]
        print(f"  {i}. {f.nome}  ({f.unidades_por_caixa} un/caixa, "
              f"{f.garrafas_por_r} garrafas/R, "
              f"{' ou '.join(str(o) for o in f.opcoes_r_por_palete)} R/palete)")

    while True:
        escolha = input("Escolha o formato (número): ").strip()
        if escolha.isdigit() and 1 <= int(escolha) <= len(codigos):
            return codigos[int(escolha) - 1]
        print("Opção inválida, tente novamente.")


def ler_inteiro_nao_negativo(mensagem: str) -> int:
    while True:
        valor = input(mensagem).strip().replace(".", "")
        if valor.isdigit():
            return int(valor)
        print("Digite um número inteiro válido (>= 0).")


def modulo1_menu() -> None:
    print("\n=== Módulo 1: Quantidade de R para a máquina DEP ===")
    codigo_formato = escolher_formato()
    caixas = ler_inteiro_nao_negativo("Quantidade de caixas a produzir: ")

    resultado = calcular_r_dep(codigo_formato, caixas)

    print("\n--- Resultado ---")
    print(resultado.resumo())


def ler_r_por_palete(codigo_formato: str, codigo_lote: str) -> int:
    """Pergunta o R por palete do lote quando o formato admite mais de uma
    configuração (ex.: 1000 ml → 5 ou 7 R). Caso contrário, usa o padrão."""
    formato = FORMATOS[codigo_formato]
    opcoes = formato.opcoes_r_por_palete
    if len(opcoes) == 1:
        return opcoes[0]
    texto_opcoes = " ou ".join(str(o) for o in opcoes)
    while True:
        valor = input(
            f"  R por palete do lote '{codigo_lote}' ({texto_opcoes}) "
            f"[Enter = {formato.r_por_palete}]: "
        ).strip()
        if not valor:
            return formato.r_por_palete
        if valor.isdigit() and int(valor) in opcoes:
            return int(valor)
        print(f"Opção inválida. Informe {texto_opcoes}.")


def ler_lotes(codigo_formato: str) -> list[LotePalete]:
    print("\nInforme os lotes de paletes que compõem o provisionamento do dia.")
    lotes: list[LotePalete] = []
    while True:
        codigo = input(
            f"Código do lote {len(lotes) + 1} (Enter para finalizar): "
        ).strip()
        if not codigo:
            if not lotes:
                print("É necessário informar ao menos um lote.")
                continue
            break
        paletes = ler_inteiro_nao_negativo(f"  Paletes do lote '{codigo}': ")
        r_por_palete = ler_r_por_palete(codigo_formato, codigo)
        lotes.append(LotePalete(codigo=codigo, paletes=paletes, r_por_palete=r_por_palete))
    return lotes


def modulo2_menu() -> None:
    print("\n=== Módulo 2: Garrafas provisionadas para a linha de produção ===")
    codigo_formato = escolher_formato()
    lotes = ler_lotes(codigo_formato)
    r_sobra = ler_inteiro_nao_negativo(
        "R que sobraram do dia anterior — aplicado ao PRIMEIRO lote (0 se não houver): "
    )
    garrafas_retorno = ler_inteiro_nao_negativo(
        "Garrafas de retorno do dia anterior — aplicado ao PRIMEIRO lote (0 se não houver): "
    )

    r_max = lotes[-1].r_por_palete or FORMATOS[codigo_formato].r_por_palete
    texto = input(
        f"R utilizados no ÚLTIMO palete do último lote '{lotes[-1].codigo}' "
        f"(1 a {r_max}; Enter = palete completo): "
    ).strip()
    r_ultimo_palete = None
    while texto:
        if texto.isdigit() and 1 <= int(texto) <= r_max:
            r_ultimo_palete = int(texto)
            break
        texto = input(f"Valor inválido. Informe de 1 a {r_max} (ou Enter): ").strip()

    resultado = calcular_garrafas_provisionadas_por_lotes(
        codigo_formato, lotes, r_sobra, garrafas_retorno, r_ultimo_palete
    )

    print("\n--- Resultado ---")
    print(resultado.resumo())


def modulo3_menu() -> None:
    print("\n=== Módulo 3: Garrafas perdidas no dia de produção ===")
    codigo_formato = escolher_formato()
    caixas_produzidas = ler_inteiro_nao_negativo("Caixas produzidas no dia: ")
    garrafas_provisionadas = ler_inteiro_nao_negativo(
        "Garrafas provisionadas — TOTAL do dia (Módulo 2): "
    )
    gr_volta = ler_inteiro_nao_negativo(
        "GR-Volta — garrafas retornadas no dia (0 se não houver): "
    )

    texto = input(
        "Garrafas do 1º lote (Módulo 2) — informe se houve mais de um lote, "
        "para calcular o total do último lote (Enter para pular): "
    ).strip().replace(".", "")
    while texto and not texto.isdigit():
        texto = input("Digite um número inteiro válido (ou Enter para pular): ").strip()
    garrafas_primeiro_lote = int(texto) if texto else None

    resultado = calcular_garrafas_perdidas(
        codigo_formato,
        caixas_produzidas,
        garrafas_provisionadas,
        gr_volta,
        garrafas_primeiro_lote,
    )

    print("\n--- Resultado ---")
    print(resultado.resumo())


def menu_principal() -> None:
    opcoes = {
        "1": ("Módulo 1 — Quantidade de R para a máquina DEP", modulo1_menu),
        "2": ("Módulo 2 — Garrafas provisionadas para a linha de produção", modulo2_menu),
        "3": ("Módulo 3 — Garrafas perdidas no dia de produção", modulo3_menu),
    }

    while True:
        print("\n===============================================")
        print(" Provisionamento e Uso de Garrafas e Caixas")
        print("===============================================")
        for chave, (titulo, _) in opcoes.items():
            print(f"  {chave}. {titulo}")
        print("  0. Sair")

        escolha = input("Escolha uma opção: ").strip()
        if escolha == "0":
            print("Encerrando. Até a próxima!")
            break
        if escolha in opcoes:
            _, funcao = opcoes[escolha]
            funcao()
        else:
            print("Opção inválida, tente novamente.")


if __name__ == "__main__":
    menu_principal()
