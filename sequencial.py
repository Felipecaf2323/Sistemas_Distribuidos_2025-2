# Fonte bibliográfica: https://programmer.ie/post/traffic/
"""
Arquivo: sequencial.py
Descrição: Executa a simulação NaSch de forma puramente sequencial
e mede o tempo total de execução.
"""

import numpy as np
import time
import modelo_nagel  # Importa o nosso arquivo de regras!

# --- Parâmetros do Experimento ---
# (Você deve variar estes valores para os seus testes)
ROAD_LENGTH = 1000   # Comprimento da estrada (células)
NUM_CARS = 200       # Número de carros
NUM_STEPS = 500      # Número de iterações (passos de tempo)

# --- Parâmetros do Modelo ---
MAX_SPEED = 5        # Velocidade máxima (células / passo)
P_SLOW = 0.3         # Probabilidade de desaceleração aleatória
# ---------------------------------

def run_simulation():
    """
    Função principal para rodar a simulação sequencial.
    """
    print("Iniciando Simulação Sequencial...")
    print(f"Parâmetros: Estrada={ROAD_LENGTH}, Carros={NUM_CARS}, Passos={NUM_STEPS}")
    print(f"Modelo: V_max={MAX_SPEED}, P_slow={P_SLOW}")
    print("-" * 30)

    # 1. Inicialização
    # Chama a função do nosso outro arquivo para criar a estrada
    current_road = modelo_nagel.inicializar_estrada(ROAD_LENGTH, NUM_CARS, MAX_SPEED)

    # 2. Medição de Tempo e Execução
    # Marca o tempo EXATAMENTE antes de começar o loop
    start_time = time.time()

    # Loop principal da simulação
    for step in range(NUM_STEPS):
        # Chama a função de atualização do nosso outro arquivo
        current_road = modelo_nagel.update_road_sequencial(current_road, MAX_SPEED, P_SLOW)
        
        # (Opcional) descomente a linha abaixo para ver o progresso
        # print(f"Passo {step + 1}/{NUM_STEPS} concluído.")

    # Marca o tempo EXATAMENTE depois que o loop termina
    end_time = time.time()
    
    total_time = end_time - start_time

    # 3. Análise (Conforme seu trabalho pede)
    print("\n" + ("-" * 30))
    print("Simulação Sequencial Concluída.")
    print(f"Tempo total de execução: {total_time:.4f} segundos")
    print("-" * 30)

# --- Ponto de Entrada do Script ---
if __name__ == "__main__":
    # Instalações necessárias (execute no terminal):
    # pip install numpy
    
    run_simulation()