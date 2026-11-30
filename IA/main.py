import argparse
import csv
import math
import os
import random
import statistics
import time

from alg_evol import gerar_matriz_distancias, algoritmo_genetico, forca_bruta, fitness, formatar_rota


def imprimir_resumo(n, rota, dist, fit, otima_dist=None, seed=None):
    if otima_dist is None:
        selo = "não verificado"
    elif math.isclose(dist, otima_dist):
        selo = "ÓTIMO GLOBAL"
    else:
        selo = f"subótimo (+{dist - otima_dist:.0f})"

    print(f"\nDEMONSTRAÇÃO — RESULTADO DA EXECUÇÃO (n = {n})")
    if seed is not None:
        print(f"Semente          : {seed}")
    print(f"Melhor rota      : {formatar_rota(rota)}")
    print(f"Distância total  : {dist:.0f}")
    print("Fitness (1/dist.): " + f"{fit:.6f}".replace(".", ","))
    print(f"Status           : {selo}")


def demonstracao_final(n=8, seed=None, pop=100, geracoes=300):
    """Roda uma execução 'de vitrine' e imprime as métricas.

    Se 'seed' for None, sorteia uma semente nova a cada execução (resultado
    dinâmico). Passe um inteiro para reproduzir uma execução específica.
    """
    if seed is None:
        seed = random.randrange(1, 10 ** 9)
    rng = random.Random(seed)
    matriz = gerar_matriz_distancias(n, limite=100, rng=rng)
    rota, dist, _ = algoritmo_genetico(
        matriz, pop_tam=pop, geracoes=geracoes, elite=2, torneio=3,
        crossover="ox", mutacao="inversion", rng=rng)

    otima_dist = None
    if n <= 10:
        _, otima_dist = forca_bruta(matriz)

    imprimir_resumo(n, rota, dist, fitness(rota, matriz), otima_dist, seed)


def avaliar_config(crossover, mutacao, n=8, sementes=30, pop=100,
                   geracoes=200, pm=0.2, supressao=5):
    """Roda o AG para várias sementes e devolve estatísticas agregadas."""
    distancias = []
    tempos = []
    status = []
    for seed in range(sementes):
        rng = random.Random(seed)
        # Reutiliza a MESMA instância por semente para comparar configurações.
        M = gerar_matriz_distancias(n, limite=100, rng=random.Random(1000 + seed))
        t0 = time.perf_counter()
        _, dist_ga, _ = algoritmo_genetico(
            M, pop_tam=pop, geracoes=geracoes, elite=2, torneio=3,
            crossover=crossover, mutacao=mutacao, rng=rng)
        tempos.append(time.perf_counter() - t0)

        if n <= 9:
            _, dist_otima = forca_bruta(M)
            distancias.append(dist_ga)
            status.append(dist_ga == dist_otima)
        else:
            distancias.append(dist_ga)

    resultado = {
        "crossover": crossover,
        "mutacao": mutacao,
        "n": n,
        "sementes": sementes,
        "dist_media": statistics.mean(distancias),
        "dist_melhor": min(distancias),
        "dist_pior": max(distancias),
        "desvio_padrao": statistics.pstdev(distancias),
        "tempo_medio_s": statistics.mean(tempos),
    }
    if status:
        resultado["taxa_otimo"] = sum(status) / len(status)
    else:
        resultado["taxa_otimo"] = ""
    return resultado


def main(seed_demo=None):
    print("=" * 78)
    print("EXPERIMENTOS - AG para o PCV (n=8, 30 sementes, pop=100, 200 gerações)")
    print("=" * 78)

    linhas = []
    for crossover in ["ox", "pmx"]:
        for mutacao in ["swap", "inversion", "insercao", "scramble"]:
            r = avaliar_config(crossover, mutacao)
            linhas.append(r)
            taxa = (f"{r['taxa_otimo']*100:5.1f}%"
                    if r["taxa_otimo"] != "" else "  n/a")
            print(f"  {crossover.upper():>3} / {mutacao:<9} -> "
                  f"média={r['dist_media']:6.1f}  melhor={r['dist_melhor']:5.0f}  "
                  f"pior={r['dist_pior']:5.0f}  ótimo={taxa}  "
                  f"t={r['tempo_medio_s']*1000:5.1f} ms")

    # Escala: n crescente com a melhor configuração encontrada.
    print("\nEscala (OX/inversion, 10 sementes por tamanho):")
    linhas_escala = []
    for n in [8, 10, 12, 15, 20]:
        r = avaliar_config("ox", "inversion", n=n, sementes=10, pop=120, geracoes=400)
        r_extra = {"n": n, "dist_media": r["dist_media"], "dist_melhor": r["dist_melhor"],
                   "dist_pior": r["dist_pior"], "tempo_medio_s": r["tempo_medio_s"]}
        linhas_escala.append(r_extra)
        print(f"  n={n:>2}: média={r['dist_media']:7.1f}  "
              f"melhor={r['dist_melhor']:6.0f}  pior={r['dist_pior']:6.0f}  "
              f"t={r['tempo_medio_s']*1000:6.1f} ms")

    os.makedirs("resultados", exist_ok=True)
    with open("resultados/experimento_operadores.csv", "w", newline="",
              encoding="utf-8") as arq:
        campos = ["crossover", "mutacao", "n", "sementes", "dist_media",
                  "dist_melhor", "dist_pior", "desvio_padrao", "tempo_medio_s",
                  "taxa_otimo"]
        w = csv.DictWriter(arq, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)

    with open("resultados/experimento_escala.csv", "w", newline="",
              encoding="utf-8") as arq:
        campos = ["n", "dist_media", "dist_melhor", "dist_pior", "tempo_medio_s"]
        w = csv.DictWriter(arq, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas_escala)

    print("\nArquivos salvos em resultados/:")
    print("  - experimento_operadores.csv")
    print("  - experimento_escala.csv")

    # Resumo final: execução de demonstração (dinâmica por padrão).
    demonstracao_final(n=8, seed=seed_demo)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Experimentos do AG para o PCV.")
    parser.add_argument("--seed", type=int, default=None,
                        help="semente da execução de demonstração "
                             "(padrão: aleatória a cada execução)")
    args = parser.parse_args()
    main(seed_demo=args.seed)
