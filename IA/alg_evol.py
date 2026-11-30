import argparse
import csv
import math
import os
import random
from itertools import permutations


# ---------------------------------------------------------------------------
# 1) Geração aleatória das distâncias
# ---------------------------------------------------------------------------
def gerar_matriz_distancias(n, limite=100, rng=None):
    """Cria uma matriz de distâncias simétrica n x n com inteiros aleatórios.

    - Diagonal principal = 0 (distância de uma cidade a ela mesma).
    - Matriz simétrica: d(i, j) = d(j, i), como no exemplo da Tabela 1.
    - Distâncias inteiras no intervalo [1, limite].
    """
    if rng is None:
        rng = random.Random()

    matriz = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d = rng.randint(1, limite)
            matriz[i][j] = d
            matriz[j][i] = d
    return matriz


def imprimir_matriz(matriz):
    """Imprime a matriz de distâncias de forma legível (estilo Tabela 1)."""
    n = len(matriz)
    largura = max(4, len(str(max(max(linha) for linha in matriz))) + 2)
    cabecalho = " " * 4 + "".join(f"{j:>{largura}}" for j in range(n))
    print(cabecalho)
    for i, linha in enumerate(matriz):
        print(f"{i:>3} " + "".join(f"{v:>{largura}}" for v in linha))


# ---------------------------------------------------------------------------
# 2) Representação do indivíduo e função de fitness
# ---------------------------------------------------------------------------
# Um indivíduo é uma lista de inteiros (permutação) com a cidade 0 FIXA na
# primeira posição, por exemplo: [0, 3, 1, 5, 2, 4, 6, 7].
# A rota é um ciclo: após a última cidade, volta para a cidade 0.

def distancia_rota(rota, matriz):
    """Distância total percorrida pelo ciclo fechado da rota."""
    total = 0
    n = len(rota)
    for i in range(n):
        total += matriz[rota[i]][rota[(i + 1) % n]]
    return total


def fitness(rota, matriz):
    """Fitness = 1 / distância. Quanto menor a distância, maior o fitness."""
    d = distancia_rota(rota, matriz)
    return 1.0 / d if d > 0 else float("inf")


# ---------------------------------------------------------------------------
# 3) População inicial
# ---------------------------------------------------------------------------
def individuo_aleatorio(n, rng):
    """Gera um tour aleatório com a cidade 0 fixa no início.

    A cidade 0 fica fixa em rota[0] e as demais (1..n-1) são embaralhadas.
    Isso garante que toda rota começa (e termina) na cidade 0.
    """
    meio = list(range(1, n))
    rng.shuffle(meio)
    return [0] + meio


def populacao_inicial(n, tamanho, rng):
    return [individuo_aleatorio(n, rng) for _ in range(tamanho)]


# ---------------------------------------------------------------------------
# 4) Seleção por torneio
# ---------------------------------------------------------------------------
def selecao_torneio(populacao, fitnesses, k, rng):
    """Seleciona o melhor indivíduo (maior fitness) entre k sorteados."""
    competidores = rng.sample(range(len(populacao)), k)
    melhor = competidores[0]
    for idx in competidores[1:]:
        if fitnesses[idx] > fitnesses[melhor]:
            melhor = idx
    return populacao[melhor][:]


# ---------------------------------------------------------------------------
# 5) Operadores de cruzamento (preservam a permutação)
# ---------------------------------------------------------------------------
# Estes operadores são aplicados apenas à parte variável do indivíduo
# (a sub-rota sem a cidade 0), que é uma permutação de 1..n-1.

def crossover_ox(p1, p2, rng):
    """Order Crossover (OX).

    1. Sorteia dois pontos de corte a <= b.
    2. Copia o trecho p1[a..b] para o filho nas mesmas posições.
    3. Preenche as posições vazias, a partir de b+1 (circularmente), com as
       cidades de p2 na ordem em que aparecem, pulando as já presentes.
    """
    n = len(p1)
    a, b = sorted(rng.sample(range(n), 2))
    filho = [None] * n
    filho[a:b + 1] = p1[a:b + 1]
    presentes = set(p1[a:b + 1])

    # ordem de leitura de p2 começando logo depois do trecho copiado
    ordem = p2[b + 1:] + p2[:b + 1]
    posicao = (b + 1) % n
    for cidade in ordem:
        if cidade not in presentes:
            filho[posicao] = cidade
            posicao = (posicao + 1) % n
    return filho


def crossover_pmx(p1, p2, rng):
    """Partially Mapped Crossover (PMX).

    1. Sorteia dois pontos de corte a <= b.
    2. Copia o trecho p1[a..b] para o filho.
    3. Para cada gene de p2 no trecho cujo valor ainda não está no filho,
       resolve o mapeamento posição-a-posição para evitar duplicatas.
    4. Preenche o restante com p2.
    """
    n = len(p1)
    a, b = sorted(rng.sample(range(n), 2))
    filho = [None] * n
    trecho = set(p1[a:b + 1])
    filho[a:b + 1] = p1[a:b + 1]

    for i in range(a, b + 1):
        gene = p2[i]
        if gene not in trecho:
            j = i
            while filho[j] is not None:
                j = p2.index(p1[j])
            filho[j] = gene

    for i in range(n):
        if filho[i] is None:
            filho[i] = p2[i]
    return filho


CROSSOVERS = {"ox": crossover_ox, "pmx": crossover_pmx}


# ---------------------------------------------------------------------------
# 6) Operadores de mutação (atuam sobre a sub-rota)
# ---------------------------------------------------------------------------
def mutacao_swap(rota, rng):
    """Troca duas posições aleatórias de lugar."""
    r = rota[:]
    i, j = rng.sample(range(len(r)), 2)
    r[i], r[j] = r[j], r[i]
    return r


def mutacao_inversao(rota, rng):
    """Inverte a ordem das cidades de um trecho escolhido."""
    r = rota[:]
    i, j = sorted(rng.sample(range(len(r)), 2))
    r[i:j + 1] = reversed(r[i:j + 1])
    return r


def mutacao_insercao(rota, rng):
    """Remove uma cidade e a insere em outra posição."""
    r = rota[:]
    i, j = rng.sample(range(len(r)), 2)
    cidade = r.pop(i)
    r.insert(j, cidade)
    return r


def mutacao_scramble(rota, rng):
    """Embaralha aleatoriamente as cidades de um subsegmento."""
    r = rota[:]
    i, j = sorted(rng.sample(range(len(r)), 2))
    trecho = r[i:j + 1]
    rng.shuffle(trecho)
    r[i:j + 1] = trecho
    return r


MUTACOES = {
    "swap": mutacao_swap,
    "inversion": mutacao_inversao,
    "insercao": mutacao_insercao,
    "scramble": mutacao_scramble,
}


# ---------------------------------------------------------------------------
# 7) Laço principal do Algoritmo Genético
# ---------------------------------------------------------------------------
def algoritmo_genetico(matriz, pop_tam=100, geracoes=300, pc=0.9, pm=0.2,
                       elite=2, torneio=3, crossover="ox", mutacao="inversion",
                       rng=None, verboso=False, script_saida=None):
    """Executa o AG e retorna (melhor_rota, melhor_distancia, historico).

    historico: lista de dicionários por geração com melhor/média distância.
    """
    if rng is None:
        rng = random.Random()
    n = len(matriz)
    cruzamento = CROSSOVERS[crossover]
    mutar = MUTACOES[mutacao]

    populacao = populacao_inicial(n, pop_tam, rng)
    fitnesses = [fitness(ind, matriz) for ind in populacao]

    historico = []
    melhor_rota = None
    melhor_dist = float("inf")

    for gen in range(geracoes):
        # Ordena índices por fitness decrescente.
        ordenados = sorted(range(pop_tam), key=lambda i: fitnesses[i], reverse=True)

        # --- Elitismo: os melhores passam intactos para a próxima geração ---
        nova_pop = [populacao[i][:] for i in ordenados[:elite]]

        # --- Geração de novos indivíduos ---
        while len(nova_pop) < pop_tam:
            p1 = selecao_torneio(populacao, fitnesses, torneio, rng)
            p2 = selecao_torneio(populacao, fitnesses, torneio, rng)

            if rng.random() < pc:
                f1_sub = cruzamento(p1[1:], p2[1:], rng)
                f2_sub = cruzamento(p2[1:], p1[1:], rng)
                f1 = [0] + f1_sub
                f2 = [0] + f2_sub
            else:
                f1, f2 = p1[:], p2[:]

            # Mutação (aplicada só na parte variável, mantendo a cidade 0).
            if rng.random() < pm:
                f1 = [0] + mutar(f1[1:], rng)
            if rng.random() < pm:
                f2 = [0] + mutar(f2[1:], rng)

            nova_pop.append(f1)
            if len(nova_pop) < pop_tam:
                nova_pop.append(f2)

        populacao = nova_pop
        fitnesses = [fitness(ind, matriz) for ind in populacao]

        # Estatísticas da geração.
        dists = [distancia_rota(ind, matriz) for ind in populacao]
        idx_melhor = min(range(pop_tam), key=lambda i: dists[i])
        melhor_gen = populacao[idx_melhor]
        dist_gen = dists[idx_melhor]
        media = sum(dists) / pop_tam

        if dist_gen < melhor_dist:
            melhor_dist = dist_gen
            melhor_rota = melhor_gen[:]

        historico.append({
            "geracao": gen + 1,
            "melhor_distancia": dist_gen,
            "media_distancia": media,
        })

        if verboso and (gen % 25 == 0 or gen == geracoes - 1):
            print(f"  geracao {gen + 1:>4}: melhor = {dist_gen:.0f} "
                  f"| media = {media:.0f}")

    if script_saida:
        with open(script_saida, "w", newline="", encoding="utf-8") as arq:
            escritor = csv.DictWriter(
                arq, fieldnames=["geracao", "melhor_distancia", "media_distancia"])
            escritor.writeheader()
            escritor.writerows(historico)

    return melhor_rota, melhor_dist, historico


# ---------------------------------------------------------------------------
# 8) Solução ótima por força bruta (apenas para validação em n pequeno)
# ---------------------------------------------------------------------------
def forca_bruta(matriz):
    """Testa todas as permutações das cidades 1..n-1 fixando a cidade 0.

    Serve somente para conferir se o AG achou o ótimo global (viável até
    n = 10, pois (n-1)! cresce muito).
    """
    n = len(matriz)
    melhor_rota, melhor_dist = None, float("inf")
    for perm in permutations(range(1, n)):
        rota = [0] + list(perm)
        d = distancia_rota(rota, matriz)
        if d < melhor_dist:
            melhor_dist, melhor_rota = d, rota
    return melhor_rota, melhor_dist


# ---------------------------------------------------------------------------
# 9) Visualização: SVG simples (sem bibliotecas externas)
# ---------------------------------------------------------------------------
def salvar_grafico_svg(historico, caminho, titulo="Convergência do AG"):
    """Gera um gráfico de linhas (melhor e média) em SVG, feito à mão."""
    largura, altura = 900, 500
    margem_esq, margem_dir, margem_topo, margem_base = 90, 30, 50, 60
    larg = largura - margem_esq - margem_dir
    alt = altura - margem_topo - margem_base

    geracoes = [h["geracao"] for h in historico]
    melhores = [h["melhor_distancia"] for h in historico]
    medias = [h["media_distancia"] for h in historico]

    gmin, gmax = min(geracoes), max(geracoes)
    vmin = min(min(melhores), min(medias))
    vmax = max(max(melhores), max(medias))
    if vmin == vmax:
        vmax = vmin + 1

    def px(g):
        return margem_esq + (g - gmin) / (gmax - gmin) * larg if gmax > gmin \
            else margem_esq + larg / 2

    def py(v):
        return margem_topo + (vmax - v) / (vmax - vmin) * alt

    def linha(vals, cor):
        pontos = " ".join(f"{px(g):.2f},{py(v):.2f}"
                          for g, v in zip(geracoes, vals))
        return f'<polyline fill="none" stroke="{cor}" stroke-width="2" ' \
               f'points="{pontos}" />'

    N_TICKS = 6
    eixo_y = []
    for i in range(N_TICKS + 1):
        val = vmin + (vmax - vmin) * i / N_TICKS
        y = py(val)
        eixo_y.append(
            f'<line x1="{margem_esq}" y1="{y:.2f}" x2="{margem_esq + larg}" '
            f'y2="{y:.2f}" stroke="#e0e0e0" stroke-width="1" />'
            f'<text x="{margem_esq - 10}" y="{y + 4:.2f}" text-anchor="end" '
            f'font-size="12" fill="#444">{val:.0f}</text>')

    eixo_x = []
    for i in range(N_TICKS + 1):
        g = gmin + (gmax - gmin) * i / N_TICKS
        x = px(g)
        eixo_x.append(
            f'<text x="{x:.2f}" y="{margem_topo + alt + 20}" '
            f'text-anchor="middle" font-size="12" fill="#444">{g:.0f}</text>')

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}">
  <rect width="100%" height="100%" fill="white"/>
  <text x="{largura/2}" y="28" text-anchor="middle" font-size="18"
        font-family="sans-serif" fill="#111">{titulo}</text>
  {''.join(eixo_y)}
  {''.join(eixo_x)}
  <line x1="{margem_esq}" y1="{margem_topo}" x2="{margem_esq}"
        y2="{margem_topo + alt}" stroke="#333" stroke-width="1.5"/>
  <line x1="{margem_esq}" y1="{margem_topo + alt}" x2="{margem_esq + larg}"
        y2="{margem_topo + alt}" stroke="#333" stroke-width="1.5"/>
  <text x="{margem_esq + larg/2}" y="{altura - 15}" text-anchor="middle"
        font-size="13" font-family="sans-serif" fill="#333">Geração</text>
  <text x="20" y="{margem_topo + alt/2}" text-anchor="middle" font-size="13"
        font-family="sans-serif" fill="#333"
        transform="rotate(-90 20 {margem_topo + alt/2})">Distância total</text>
  {linha(medias, "#e67e22")}
  {linha(melhores, "#1f77b4")}
  <rect x="{margem_esq + larg - 240}" y="{margem_topo + 8}" width="230"
        height="46" fill="white" stroke="#ccc"/>
  <line x1="{margem_esq + larg - 228}" y1="{margem_topo + 24}"
        x2="{margem_esq + larg - 198}" y2="{margem_topo + 24}"
        stroke="#1f77b4" stroke-width="2"/>
  <text x="{margem_esq + larg - 190}" y="{margem_topo + 28}"
        font-size="12" fill="#333" font-family="sans-serif">Melhor distância</text>
  <line x1="{margem_esq + larg - 228}" y1="{margem_topo + 44}"
        x2="{margem_esq + larg - 198}" y2="{margem_topo + 44}"
        stroke="#e67e22" stroke-width="2"/>
  <text x="{margem_esq + larg - 190}" y="{margem_topo + 48}"
        font-size="12" fill="#333" font-family="sans-serif">Média da população</text>
</svg>'''

    with open(caminho, "w", encoding="utf-8") as arq:
        arq.write(svg)
    return caminho


def sparkline_ascii(vals):
    """Mini-gráfico ASCII para ver a convergência direto no terminal."""
    blocos = "▁▂▃▄▅▆▇█"
    vmin, vmax = min(vals), max(vals)
    if vmax == vmin:
        return blocos[0] * len(vals)
    saida = []
    for v in vals:
        idx = int((v - vmin) / (vmax - vmin) * (len(blocos) - 1))
        saida.append(blocos[idx])
    return "".join(saida)


# ---------------------------------------------------------------------------
# 10) Programa principal
# ---------------------------------------------------------------------------
def formatar_rota(rota):
    return " -> ".join(str(c) for c in rota) + f" -> {rota[0]}"


def main():
    parser = argparse.ArgumentParser(
        description="Algoritmo Genético para o Problema do Caixeiro Viajante.")
    parser.add_argument("--n", type=int, default=8,
                        help="número de cidades (mínimo 8) [default: 8]")
    parser.add_argument("--pop", type=int, default=100,
                        help="tamanho da população [default: 100]")
    parser.add_argument("--geracoes", type=int, default=300,
                        help="número de gerações [default: 300]")
    parser.add_argument("--pc", type=float, default=0.9,
                        help="probabilidade de cruzamento [default: 0.9]")
    parser.add_argument("--pm", type=float, default=0.2,
                        help="probabilidade de mutação [default: 0.2]")
    parser.add_argument("--elite", type=int, default=2,
                        help="número de indivíduos elitistas [default: 2]")
    parser.add_argument("--torneio", type=int, default=3,
                        help="tamanho do torneio na seleção [default: 3]")
    parser.add_argument("--crossover", choices=list(CROSSOVERS), default="ox",
                        help="operador de cruzamento [default: ox]")
    parser.add_argument("--mutacao", choices=list(MUTACOES), default="inversion",
                        help="operador de mutação [default: inversion]")
    parser.add_argument("--limite", type=int, default=100,
                        help="distância máxima entre duas cidades [default: 100]")
    parser.add_argument("--seed", type=int, default=42,
                        help="semente aleatória [default: 42]")
    parser.add_argument("--validar", action="store_true",
                        help="compara com a solução ótima por força bruta")
    parser.add_argument("--saida", type=str, default="resultados",
                        help="pasta de saída dos artefatos [default: resultados]")
    args = parser.parse_args()

    if args.n < 8:
        parser.error("o enunciado exige no mínimo 8 cidades (--n >= 8).")

    rng = random.Random(args.seed)
    matriz = gerar_matriz_distancias(args.n, limite=args.limite, rng=rng)

    print("=" * 70)
    print("PROBLEMA DO CAIXEIRO VIAJANTE - ALGORITMO GENÉTICO")
    print("=" * 70)
    print(f"cidades={args.n}  pop={args.pop}  geracoes={args.geracoes}  "
          f"pc={args.pc}  pm={args.pm}  elite={args.elite}")
    print(f"crossover={args.crossover}  mutacao={args.mutacao}  seed={args.seed}")
    print("\nMatriz de distâncias (linhas/colunas = cidades):")
    imprimir_matriz(matriz)

    os.makedirs(args.saida, exist_ok=True)
    csv_saida = os.path.join(args.saida, "convergencia.csv")

    print("\nExecutando o algoritmo genético...")
    melhor_rota, melhor_dist, historico = algoritmo_genetico(
        matriz, pop_tam=args.pop, geracoes=args.geracoes, pc=args.pc, pm=args.pm,
        elite=args.elite, torneio=args.torneio, crossover=args.crossover,
        mutacao=args.mutacao, rng=rng, verboso=True, script_saida=csv_saida)

    print("\n" + "-" * 70)
    print("RESULTADO")
    print("-" * 70)
    print(f"Melhor rota encontrada : {formatar_rota(melhor_rota)}")
    print(f"Distância total        : {melhor_dist:.0f}")
    print(f"Fitness (1/distância)  : {fitness(melhor_rota, matriz):.8f}")

    if args.validar:
        if args.n <= 10:
            otima_rota, otima_dist = forca_bruta(matriz)
            status = "ÓTIMO GLOBAL encontrado" if math.isclose(
                melhor_dist, otima_dist) else "subótimo"
            print(f"\nForça bruta (ótimo)    : {formatar_rota(otima_rota)}")
            print(f"Distância ótima        : {otima_dist:.0f}  ->  {status}")
        else:
            print("\n[aviso] --validar só é viável para n <= 10.")

    svg = os.path.join(args.saida, "convergencia.svg")
    salvar_grafico_svg(historico, svg,
                       titulo=f"Convergência do AG (n={args.n}, "
                              f"{args.crossover.upper()}/{args.mutacao})")
    print(f"\nArtefatos salvos em '{args.saida}/':")
    print(f"  - {os.path.basename(csv_saida)} (melhor/média por geração)")
    print(f"  - {os.path.basename(svg)} (gráfico de convergência)")

    print("\nConvergência (menor = melhor):")
    passos = max(1, len(historico) // 80)
    print("  melhor: " + sparkline_ascii(
        [h["melhor_distancia"] for h in historico][::passos]))

    return melhor_rota, melhor_dist


if __name__ == "__main__":
    main()
