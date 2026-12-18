# Provisionamento de Garrafas e Caixas

Sistema para cálculo de provisionamento e uso de garrafas e caixas de garrafas
em linha de engarrafamento, com um programa em Python e um site estático para
acesso interativo.

## 🔗 Site publicado

> Depois de ativar o GitHub Pages, cole aqui a URL gerada, por exemplo:
> `https://seuusuario.github.io/provisionamento-garrafas/`

## 📦 Premissas do negócio

| Formato | Garrafas por caixa | R por palete | Garrafas por R |
|---|---|---|---|
| 1000 ml | 6 | 5 ou 7 (padrão: 5) | 217 |
| 414 ml | 12 | 8 | 440 |

Essas premissas estão centralizadas em [`provisionamento/constantes.py`](provisionamento/constantes.py)
e replicadas no site (`index.html`) para que os dois cálculos fiquem sempre consistentes.

## 🧮 Módulos disponíveis

### Módulo 1 — Quantidade de R para a máquina DEP
Calcula quantos "R" são necessários para atender uma produção:

```
garrafas totais   = caixas a produzir × garrafas por caixa
R necessário      = arredondar_para_cima(garrafas totais ÷ garrafas por R)
```

Implementado em [`provisionamento/modulo1_dep.py`](provisionamento/modulo1_dep.py).

### Módulo 2 — Garrafas provisionadas para a linha de produção
O provisionamento do dia pode ser formado por um ou mais **lotes de paletes**,
cada um identificado por um código. O cálculo é feito **separadamente por
lote**:

```
R do lote       = paletes do lote × R por palete do lote
garrafas do lote = R do lote × garrafas por R do formato
```

O palete de 1000 ml pode ter **5 ou 7 R**, e essa configuração é escolhida
**por lote** (no site, um seletor em cada linha de lote; no CLI, uma pergunta
por lote). O formato de 414 ml tem sempre 8 R.

A sobra de R e as garrafas de retorno do dia anterior são aplicadas **uma
única vez, somente no primeiro lote** informado:

```
R do primeiro lote        += R que sobraram do dia anterior
garrafas do primeiro lote += garrafas de retorno do dia anterior
```

No **último lote utilizado**, o último palete pode estar parcialmente
utilizado (de 1 até o máximo de R do palete, ex.: 1 a 7). Nesse caso:

```
R do último lote = (paletes - 1) × R por palete + R utilizados no último palete
```

Se o campo não for informado, o último palete é considerado completo.

O total do dia é a soma das garrafas provisionadas de todos os lotes.

Implementado em [`provisionamento/modulo2_provisionamento.py`](provisionamento/modulo2_provisionamento.py).

### Módulo 3 — Garrafas perdidas no dia de produção
Calcula as garrafas perdidas (quebradas ou jogadas fora) e o total do
último lote:

```
garrafas produzidas = caixas produzidas × garrafas por caixa do formato
garrafas perdidas   = garrafas provisionadas (total) - garrafas produzidas - GR-Volta
```

`GR-Volta` são as garrafas retornadas no dia (se houver).

Quando o provisionamento teve **mais de um lote**, o total do último lote
é calculado em duas etapas — primeiro o valor utilizado, depois as perdas:

```
valor utilizado do último lote = garrafas produzidas - garrafas do 1º lote
total do último lote           = valor utilizado + garrafas perdidas
```

O **primeiro lote não tem perda** e permanece com a quantidade calculada no
Módulo 2. Informar as garrafas do 1º lote é opcional — sem ele, só as
garrafas perdidas são calculadas.

`garrafas provisionadas` e `garrafas do 1º lote` normalmente vêm do Módulo 2
— no site, há botões de atalho para reaproveitar esses valores. Se algum
resultado for negativo, o programa e o site sinalizam uma inconsistência nos
dados informados.

Implementado em [`provisionamento/modulo3_perdas.py`](provisionamento/modulo3_perdas.py).

## 🖥️ Usando o site

O site (`index.html`) não precisa de instalação nem de servidor: é um arquivo
único em HTML/CSS/JavaScript. Basta abrir no navegador (localmente com duplo
clique, ou pela URL publicada no GitHub Pages).

1. Escolha o formato da garrafa (1000 ml ou 414 ml)
2. Informe a quantidade de caixas a produzir
3. Clique em **Calcular R**
4. Veja o resultado, o passo a passo do cálculo e a ocupação visual por palete

## 🐍 Usando o programa Python

Requer apenas Python 3.10+ (nenhuma dependência externa).

```bash
cd provisionamento
python main.py
```

O menu interativo guia pela escolha do módulo, formato e quantidade de caixas.

Também é possível usar as funções diretamente em outro script:

```python
from provisionamento.modulo1_dep import calcular_r_dep

resultado = calcular_r_dep("1000ml", caixas=500)
print(resultado.resumo())
```

## 📁 Estrutura do repositório

```
.
├── index.html                    # Site (front-end) — publicado via GitHub Pages
├── README.md
└── provisionamento/
    ├── constantes.py              # Premissas de negócio (formatos, caixas, paletes)
    ├── modulo1_dep.py             # Módulo 1: cálculo de R para a máquina DEP
    ├── modulo2_provisionamento.py # Módulo 2: garrafas provisionadas por lote
    ├── modulo3_perdas.py          # Módulo 3: garrafas perdidas no dia
    └── main.py                    # Menu de linha de comando
```

## ⚠️ Observação sobre o GitHub Pages

O GitHub Pages publica apenas arquivos estáticos. O `index.html` funciona
normalmente porque o cálculo do Módulo 1 é feito em JavaScript, no próprio
navegador. Os arquivos `.py` ficam disponíveis no repositório como
código-fonte, mas não são executados pelo site publicado.
