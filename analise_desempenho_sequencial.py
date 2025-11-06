# arquivo: analise_desempenho_sequencial.py
"""
Arquivo: analise_desempenho_sequencial.py (Nome antigo: analise_desempenho.py)
Descrição: Executa múltiplos testes da versão sequencial para gerar
a tabela de desempenho (tempo × tamanho do problema).
VERSÃO PADRONIZADA
"""

import csv
import time
import numpy as np
import modelo_nagel

# --- Parâmetros PADRONIZADOS (do teste mestre) ---
MAX_SPEED = 5
P_SLOW = 0.3
NUM_STEPS = 200
REPETICOES = 3
tamanhos = [1000, 5000, 10000, 20000] # Tamanhos da estrada
# ---------------------------------------------------

def medir_tempo(road_length, num_cars, num_steps):
    """
    Roda a simulação uma vez e retorna o tempo total em segundos.
    """
    # Garante que cada teste comece com uma estrada aleatória diferente
    road = modelo_nagel.inicializar_estrada(road_length, num_cars, MAX_SPEED)
    
    # time.perf_counter() é mais preciso para medir benchmarks
    start = time.perf_counter()
    
    for _ in range(num_steps):
        road = modelo_nagel.update_road_sequencial(road, MAX_SPEED, P_SLOW)
        
    end = time.perf_counter()
    return end - start


def gerar_tabela_resultados_sequencial():
    
    print(f"Iniciando análise sequencial. {REPETICOES} repetições por teste.")
    print(f"Passos de simulação: {NUM_STEPS}\n")
    
    # O nome do arquivo agora é específico
    with open("resultados_sequencial.csv", "w", newline="") as f:
        writer = csv.writer(f)
        
        # Adiciona 'num_threads' = 1 para facilitar a junção dos dados no gráfico
        writer.writerow(["tamanho_estrada", "num_carros", "num_threads", "tempo_medio_s", "desvio_padrao_s"])

        # Loop usa os parâmetros padronizados definidos acima
        for L in tamanhos:
            N = L // 5  # Ocupação de 20%
            
            print(f"Testando: Estrada={L}, Carros={N}, Threads=1...")
            
            # Roda N repetições para tirar a média e desvio padrão
            # Passa NUM_STEPS como argumento
            tempos = [medir_tempo(L, N, NUM_STEPS) for _ in range(REPETICOES)]
            
            media = np.mean(tempos)
            desvio = np.std(tempos)
            
            # Salva a linha no CSV, incluindo o "1" para num_threads
            writer.writerow([L, N, 1, round(media, 4), round(desvio, 4)])
            print(f"  -> Média={media:.4f}s, Desvio={desvio:.4f}s")

    print("\nTabela salva em resultados_sequencial.csv ✅")


if __name__ == "__main__":
    gerar_tabela_resultados_sequencial()