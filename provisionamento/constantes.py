"""
Constantes de referência para o sistema de provisionamento de garrafas.

Qualquer alteração de premissas do negócio (unidades por caixa, garrafas
por R, quantidade de R por palete etc.) deve ser feita apenas neste
arquivo, para manter os módulos de cálculo desacoplados das regras.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FormatoGarrafa:
    """Representa as regras de empacotamento de um formato de garrafa."""

    nome: str                  # rótulo do formato, ex: "1000 ml"
    volume_ml: int              # volume unitário da garrafa, em ml
    unidades_por_caixa: int     # quantidade de garrafas em uma caixa
    r_por_palete: int           # configuração PADRÃO de "R" por palete
    garrafas_por_r: int         # quantidade de garrafas em cada "R"
    # Configurações possíveis de R por palete. Se vazio, o formato só
    # admite `r_por_palete`. Ex.: o palete de 1000 ml pode ter 5 ou 7 R.
    r_por_palete_opcoes: tuple = ()

    @property
    def opcoes_r_por_palete(self) -> tuple:
        return self.r_por_palete_opcoes or (self.r_por_palete,)

    def validar_r_por_palete(self, valor: int) -> int:
        """Retorna `valor` se for uma configuração válida de R por palete
        para este formato; caso contrário lança ValueError."""
        if valor not in self.opcoes_r_por_palete:
            opcoes = " ou ".join(str(o) for o in self.opcoes_r_por_palete)
            raise ValueError(
                f"O palete de {self.nome} pode ter {opcoes} R (informado: {valor})."
            )
        return valor

    @property
    def garrafas_por_palete(self) -> int:
        """Garrafas por palete na configuração padrão."""
        return self.r_por_palete * self.garrafas_por_r


# Catálogo central dos formatos suportados hoje.
# Para adicionar um novo formato de garrafa, basta incluir uma nova
# entrada aqui — os módulos de cálculo já sabem lidar com qualquer
# formato cadastrado neste dicionário.
FORMATOS: dict[str, FormatoGarrafa] = {
    "1000ml": FormatoGarrafa(
        nome="1000 ml",
        volume_ml=1000,
        unidades_por_caixa=6,
        r_por_palete=5,            # padrão
        garrafas_por_r=217,
        r_por_palete_opcoes=(5, 7),  # o palete pode ter 5 ou 7 R
    ),
    "414ml": FormatoGarrafa(
        nome="414 ml",
        volume_ml=414,
        unidades_por_caixa=12,
        r_por_palete=8,
        garrafas_por_r=440,
    ),
}


def obter_formato(codigo: str) -> FormatoGarrafa:
    """Busca um formato pelo código (ex: '1000ml' ou '414ml').

    Lança ValueError com uma mensagem amigável se o código não existir,
    para que as camadas de CLI/web possam apenas repassar a mensagem.
    """
    try:
        return FORMATOS[codigo]
    except KeyError as exc:
        disponiveis = ", ".join(FORMATOS.keys())
        raise ValueError(
            f"Formato de garrafa '{codigo}' não reconhecido. "
            f"Formatos disponíveis: {disponiveis}."
        ) from exc
