import socket
import numpy as np
import time
import modelo_nagel
import pickle # Para enviar objetos python (como arrays numpy)

# --- Parâmetros do Experimento ---
ROAD_LENGTH = 1000
NUM_CARS = 300
NUM_STEPS = 200
NUM_WORKERS = 4 # Quantos clientes (workers) vão se conectar

HOST = '127.0.0.1' # Roda localmente (localhost)
PORT = 65432
# ----------------------------------

print("Iniciando Servidor...")
estrada = modelo_nagel.inicializar_estrada(ROAD_LENGTH, NUM_CARS)
segmentos = np.array_split(estrada, NUM_WORKERS)
conexoes_workers = []

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen(NUM_WORKERS)
    print(f"Servidor ouvindo na porta {PORT}. Esperando {NUM_WORKERS} workers...")
    
    for i in range(NUM_WORKERS):
        conn, addr = s.accept()
        conexoes_workers.append(conn)
        print(f"Worker {i} conectado por {addr}")

    print("Todos os workers conectados. Iniciando simulação.")
    
    # 3. Medição de Tempo e Execução
    start_time = time.time()

    for step in range(NUM_STEPS):
        # 1. Enviar trabalho para cada worker
        for i, conn in enumerate(conexoes_workers):
            # Lógica complexa: enviar o segmento E as infos de borda
            # Por enquanto, vamos só enviar o segmento
            dados = pickle.dumps(segmentos[i])
            conn.sendall(dados)
            
        # 2. Receber resultados de cada worker
        novos_segmentos = []
        for i, conn in enumerate(conexoes_workers):
            dados_recebidos = conn.recv(4096) # Ajustar buffer
            segmento_atualizado = pickle.loads(dados_recebidos)
            novos_segmentos.append(segmento_atualizado)
        
        # 3. Rejuntar a estrada
        estrada = np.concatenate(novos_segmentos)
        segmentos = np.array_split(estrada, NUM_WORKERS) # Re-divide para próximo passo
        
    end_time = time.time()
    total_time = end_time - start_time

    print(f"\n--- Resultado Distribuído ---")
    print(f"Tempo total de execução: {total_time:.4f} segundos")
    
    # Fecha conexões
    for conn in conexoes_workers:
        conn.close()