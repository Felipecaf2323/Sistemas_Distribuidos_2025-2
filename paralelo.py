import numpy as np
import time
import threading
import modelo_nagel  # Usado APENAS para inicializar a estrada

#1000 300 200 4

# --- Parâmetros do Experimento ---
ROAD_LENGTH = 1000     # Tamanho da estrada
NUM_CARS = 300          # Número de carros
NUM_STEPS = 500         # Quantidade de iterações da simulação
NUM_THREADS = 6         # Número de threads

# --- Parâmetros do Modelo NaSch (Precisamos deles aqui) ---
MAX_SPEED = 5           # Velocidade máxima (Ex: 5)
P_SLOW = 0.3            # Probabilidade de desacelerar (Ex: 0.3)
# ----------------------------------

# --- Globais para a Simulação (Estratégia de Buffer Duplo) ---

# 'estrada_atual' é de onde as threads leem o estado no início do passo
estrada_atual = modelo_nagel.inicializar_estrada(ROAD_LENGTH, NUM_CARS, MAX_SPEED)

# 'estrada_proxima' é onde as threads escrevem o novo estado
# Começa vazia (-1)
estrada_proxima = np.full_like(estrada_atual, -1)

# Barreira para sincronizar threads em cada passo da simulação
# Garante que todas as threads terminem um passo antes de começar o próximo
barreira = threading.Barrier(NUM_THREADS)

# -----------------------------------------------------------------
# LÓGICA DE ATUALIZAÇÃO (Trazida para paralelo.py)
# Esta é a função que faltava, que aplica as 4 regras para 1 carro
# -----------------------------------------------------------------
def atualizar_carro_paralelo(i, road_read, road_write, road_length, max_speed, p_slow):
    """
    Aplica as 4 regras de NaSch para o carro na posição 'i' da 'road_read'
    e escreve o resultado na 'road_write'.
    """
    
    # Verifica se há um carro nesta célula
    if road_read[i] != -1:
        
        # Pega a velocidade atual do carro
        speed = road_read[i]
        
        # --- Aplicação das 4 Regras ---

        # Regra 1: Aceleração
        if speed < max_speed:
            speed += 1
        
        # Regra 2: Desaceleração (Evitar Colisão)
        # Calcula a distância até o próximo carro lendo da 'road_read'
        distance = 1
        # Procura à frente (com wrap-around) até encontrar um carro ou atingir a 'speed'
        while distance <= speed and road_read[(i + distance) % road_length] == -1:
            distance += 1
        
        # A distância real é 'distance - 1' células vazias
        distance -= 1 
        speed = min(speed, distance)
        
        # Regra 3: Aleatorização
        if speed > 0 and np.random.rand() < p_slow:
            speed -= 1
            
        # Regra 4: Movimento
        # Calcula a nova posição e coloca o carro lá na 'road_write'
        new_position = (i + speed) % road_length
        road_write[new_position] = speed

# -----------------------------------------------------------------
# FUNÇÃO DA THREAD (Worker)
# -----------------------------------------------------------------
def worker_thread(id_thread, inicio, fim):
    """
    Cada thread processa um intervalo [inicio, fim) da estrada.
    Sincroniza com as demais a cada passo.
    """
    # Referencia as estradas globais
    global estrada_atual, estrada_proxima

    for _ in range(NUM_STEPS):
        
        # 1. Calcular o novo estado
        # Lemos de 'estrada_atual' e escrevemos em 'estrada_proxima'
        # Cada thread cuida apenas do seu segmento [inicio, fim)
        for i in range(inicio, fim):
            atualizar_carro_paralelo(
                i, 
                estrada_atual,   # Fonte de leitura
                estrada_proxima, # Alvo de escrita
                ROAD_LENGTH, 
                MAX_SPEED, 
                P_SLOW
            )

        # 2. Sincronização
        # Espera que TODAS as threads terminem de calcular seu segmento
        barreira.wait()

        # 3. Troca de Buffer (Swap) e Limpeza
        # Apenas UMA thread (ex: a thread 0) precisa fazer esta parte
        if id_thread == 0:
            # O 'proxima' (que está preenchido) vira o 'atual' para o próximo loop
            # Usamos np.copy() para criar um novo objeto de fato
            estrada_atual = np.copy(estrada_proxima)
            
            # Limpamos o 'proxima' para que ele esteja pronto para a *próxima* iteração
            estrada_proxima.fill(-1)

        # 4. Sincronização Final
        # Espera a thread 0 terminar a troca e limpeza antes de 
        # todas as threads começarem o próximo passo (próximo loop do 'for')
        barreira.wait()

    # print(f"Thread {id_thread} finalizou.")


# --- Função principal ---
def main():
    print(f"\nIniciando Simulação Paralela...")
    print(f"Threads: {NUM_THREADS}, Estrada: {ROAD_LENGTH}, Carros: {NUM_CARS}")
    print(f"Passos: {NUM_STEPS}, Max Speed: {MAX_SPEED}, P_Slow: {P_SLOW:.2f}")

    # Dividir a estrada igualmente entre as threads
    tamanho_segmento = ROAD_LENGTH // NUM_THREADS
    threads = []

    start_time = time.time()

    # Criar e iniciar threads
    for i in range(NUM_THREADS):
        inicio = i * tamanho_segmento
        # Garante que a última thread vá até o fim, caso a divisão não seja perfeita
        fim = (i + 1) * tamanho_segmento if i < NUM_THREADS - 1 else ROAD_LENGTH
        
        t = threading.Thread(target=worker_thread, args=(i, inicio, fim))
        threads.append(t)
        t.start()

    # Esperar todas terminarem
    for t in threads:
        t.join()

    end_time = time.time()
    total_time = end_time - start_time

    print(f"\n--- Resultado Paralelo ---")
    print(f"Tempo total de execução: {total_time:.4f} segundos")

    # Retornar o tempo (útil se quiser salvar em tabela)
    return total_time


if __name__ == "__main__":
    main()