# arquivo: analise_desempenho_paralelo.py
"""
Arquivo: analise_desempenho_paralelo.py
Descrição: Executa múltiplos testes da versão paralela para gerar
a tabela de desempenho (tempo × tamanho × threads).
"""

import csv
import time
import numpy as np
import threading
import modelo_nagel # Para inicializar a estrada

# --- Parâmetros da Simulação (Constantes) ---
# Você pode importar do seu 'paralelo.py' se preferir
MAX_SPEED = 5
P_SLOW = 0.3
NUM_STEPS = 200 # Reduzi para os testes serem mais rápidos, ajuste se necessário
REPETICOES = 3  # 5 pode demorar muito, comece com 3

# -----------------------------------------------------------------
# LÓGICA DE ATUALIZAÇÃO (Trazida de paralelo.py)
# -----------------------------------------------------------------
def atualizar_carro_paralelo(i, road_read, road_write, road_length, max_speed, p_slow):
    """
    Aplica as 4 regras de NaSch para o carro na posição 'i' da 'road_read'
    e escreve o resultado na 'road_write'.
    """
    if road_read[i] != -1:
        speed = road_read[i]
        
        # Regra 1: Aceleração
        if speed < max_speed:
            speed += 1
        
        # Regra 2: Desaceleração (Evitar Colisão)
        distance = 1
        while distance <= speed and road_read[(i + distance) % road_length] == -1:
            distance += 1
        distance -= 1 
        speed = min(speed, distance)
        
        # Regra 3: Aleatorização
        if speed > 0 and np.random.rand() < p_slow:
            speed -= 1
            
        # Regra 4: Movimento
        new_position = (i + speed) % road_length
        road_write[new_position] = speed

# -----------------------------------------------------------------
# CLASSE DE SIMULAÇÃO (Encapsula a lógica de paralelo.py)
# -----------------------------------------------------------------
class SimulacaoParalela:
    """Encapsula uma simulação paralela completa para ser executada."""
    
    def __init__(self, road_length, num_cars, num_steps, num_threads, max_speed, p_slow):
        # Parâmetros
        self.road_length = road_length
        self.num_steps = num_steps
        self.num_threads = num_threads
        self.max_speed = max_speed
        self.p_slow = p_slow

        # Buffers de estado
        self.estrada_atual = modelo_nagel.inicializar_estrada(road_length, num_cars, max_speed)
        self.estrada_proxima = np.full_like(self.estrada_atual, -1)
        
        # Sincronização
        self.barreira = threading.Barrier(num_threads)
        
    def _worker_thread(self, id_thread, inicio, fim):
        """Função executada por cada thread."""
        
        for _ in range(self.num_steps):
            # 1. Calcular o novo estado
            for i in range(inicio, fim):
                atualizar_carro_paralelo(
                    i, 
                    self.estrada_atual,
                    self.estrada_proxima,
                    self.road_length, 
                    self.max_speed, 
                    self.p_slow
                )

            # 2. Sincronização
            self.barreira.wait()

            # 3. Troca de Buffer (feita apenas pela thread 0)
            if id_thread == 0:
                self.estrada_atual = np.copy(self.estrada_proxima)
                self.estrada_proxima.fill(-1)

            # 4. Sincronização Final
            self.barreira.wait()

    def run(self):
        """Inicia e cronometra a simulação."""
        threads = []
        tamanho_segmento = self.road_length // self.num_threads

        start_time = time.perf_counter()

        for i in range(self.num_threads):
            inicio = i * tamanho_segmento
            fim = (i + 1) * tamanho_segmento if i < self.num_threads - 1 else self.road_length
            
            t = threading.Thread(target=self._worker_thread, args=(i, inicio, fim))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        end_time = time.perf_counter()
        return end_time - start_time

# -----------------------------------------------------------------
# FUNÇÃO PRINCIPAL DE TESTE
# -----------------------------------------------------------------
def gerar_tabela_resultados_paralelo():
    # --- Parâmetros de Teste ---
    tamanhos = [1000, 5000, 10000, 20000] # Tamanhos da estrada
    # Baseado nos seus 6 núcleos / 12 threads
    lista_threads = [2, 4, 6, 8, 12]       
    # ---------------------------

    print(f"Iniciando análise paralela. {REPETICOES} repetições por teste.")
    print(f"Passos de simulação: {NUM_STEPS}\n")
    
    with open("resultados_paralelo.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["tamanho_estrada", "num_carros", "num_threads", "tempo_medio_s", "desvio_padrao_s"])

        for L in tamanhos:
            N = L // 5  # Ocupação de 20%

            for T in lista_threads:
                tempos = []
                print(f"Testando: Estrada={L}, Carros={N}, Threads={T}...")
                
                for _ in range(REPETICOES):
                    # Cria uma NOVA simulação para cada repetição
                    sim = SimulacaoParalela(L, N, NUM_STEPS, T, MAX_SPEED, P_SLOW)
                    tempos.append(sim.run())
                
                media = np.mean(tempos)
                desvio = np.std(tempos)
                
                writer.writerow([L, N, T, round(media, 4), round(desvio, 4)])
                print(f"  -> Média={media:.4f}s, Desvio={desvio:.4f}s")

    print("\nTabela salva em resultados_paralelo.csv ✅")


if __name__ == "__main__":
    gerar_tabela_resultados_paralelo()