import numpy as np
import time
import threading
import modelo_nagel

# --- Parâmetros do Experimento ---
ROAD_LENGTH = 1000
NUM_CARS = 300
NUM_STEPS = 200
NUM_THREADS = 4 # Número de threads para dividir o trabalho

# ----------------------------------

# Esta será a função que cada Thread vai executar
def worker_thread(id_thread, segmento_estrada, barreira):
    """
    Função executada por cada thread.
    id_thread: Apenas um ID (0, 1, 2...)
    segmento_estrada: O pedaço da estrada que esta thread processa
    barreira: Objeto de sincronização para esperar as outras
    """
    
    # Esta é a parte mais importante
    # A thread precisa aplicar as regras no seu segmento.
    # ELA VAI PRECISAR DA INFORMAÇÃO DE BORDA (o carro da frente)
    # Esta informação terá que ser compartilhada entre as threads.
    
    # ... Lógica da thread ...
    
    # Exemplo de sincronização:
    # for _ in range(NUM_STEPS):
    #     ... calcula meu novo estado ...
    #
    #     barreira.wait() # Espera todas as threads terminarem
    #
    #     ... atualiza o estado (copia o novo p/ o antigo) ...
    #
    #     barreira.wait() # Espera todas atualizarem antes de recomeçar
    pass


print(f"Iniciando Simulação Paralela...")
print(f"Threads: {NUM_THREADS}, Estrada: {ROAD_LENGTH}, Carros: {NUM_CARS}, Passos: {NUM_STEPS}")

# 1. Inicialização
estrada = modelo_nagel.inicializar_estrada(ROAD_LENGTH, NUM_CARS)

# 2. Dividir a estrada para as threads
# np.array_split divide um array em N pedaços quase iguais
segmentos_estrada = np.array_split(estrada, NUM_THREADS)
threads = []
barreira = threading.Barrier(NUM_THREADS) # Objeto de sincronização

# 3. Medição de Tempo e Execução
start_time = time.time()

# Criar e iniciar as threads
for i in range(NUM_THREADS):
    t = threading.Thread(target=worker_thread, args=(i, segmentos_estrada[i], barreira))
    threads.append(t)
    t.start()

# Esperar todas as threads terminarem
for t in threads:
    t.join()

end_time = time.time()
total_time = end_time - start_time

print(f"\n--- Resultado Paralelo ---")
print(f"Tempo total de execução: {total_time:.4f} segundos")