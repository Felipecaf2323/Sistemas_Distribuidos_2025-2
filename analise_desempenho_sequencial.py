# arquivo: analise_desempenho.py
"""
Arquivo: analise_desempenho.py
Descrição: Executa múltiplos testes da versão sequencial para gerar
a tabela de desempenho (tempo × tamanho do problema).
"""

import csv
import time
import numpy as np
import modelo_nagel
from sequencial import MAX_SPEED, P_SLOW, NUM_STEPS  # Reaproveita seus parâmetros

def medir_tempo(road_length, num_cars):
    """
    Roda a simulação uma vez e retorna o tempo total em segundos.
    """
    road = modelo_nagel.inicializar_estrada(road_length, num_cars, MAX_SPEED)
    start = time.perf_counter()
    for _ in range(NUM_STEPS):
        road = modelo_nagel.update_road_sequencial(road, MAX_SPEED, P_SLOW)
    end = time.perf_counter()
    return end - start


def gerar_tabela_resultados():
    tamanhos = [100, 500, 1000, 2000, 4000]  # Tamanhos da estrada
    num_carros = [t // 5 for t in tamanhos]  # Exemplo: 20% da estrada ocupada
    repeticoes = 5  # Quantas vezes rodar cada configuração

    with open("resultados_seq.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["tamanho_estrada", "num_carros", "tempo_medio_s", "desvio_padrao_s"])

        for L, N in zip(tamanhos, num_carros):
            tempos = [medir_tempo(L, N) for _ in range(repeticoes)]
            media = np.mean(tempos)
            desvio = np.std(tempos)
            writer.writerow([L, N, round(media, 4), round(desvio, 4)])
            print(f"{L=}, {N=}, média={media:.4f}s, desvio={desvio:.4f}s")

    print("\nTabela salva em resultados_seq.csv ✅")


if __name__ == "__main__":
    gerar_tabela_resultados()
