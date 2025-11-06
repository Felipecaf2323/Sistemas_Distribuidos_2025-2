# arquivo: servidor.py
"""
Servidor (Mestre) para a simulação de tráfego distribuída.
Coordena os workers, envia a estrada inteira e recebe os segmentos atualizados.
"""
import socket
import numpy as np
import time
import pickle
import struct # Para enviar/receber o tamanho das mensagens

# --- Parâmetros do Experimento ---
ROAD_LENGTH = 1000
NUM_CARS = 300
NUM_STEPS = 500
NUM_WORKERS = 4 # Quantos clientes (workers) vão se conectar

# --- Parâmetros do Modelo ---
MAX_SPEED = 5
P_SLOW = 0.3

HOST = '127.0.0.1' # Roda localmente (localhost)
PORT = 65432
# ----------------------------------

# --- Funções Auxiliares de Rede ---
def send_msg(sock, msg):
    """ Envia uma mensagem pickle prefixando com seu tamanho."""
    msg_pickle = pickle.dumps(msg)
    # 'I' = unsigned int, 4 bytes
    msg_len = struct.pack('I', len(msg_pickle))
    sock.sendall(msg_len + msg_pickle)

def recv_msg(sock):
    """ Recebe uma mensagem pickle lendo primeiro o seu tamanho."""
    # Recebe os 4 bytes do cabeçalho
    header = sock.recv(4)
    if not header:
        return None
    msg_len = struct.unpack('I', header)[0]
    
    # Recebe os dados com base no tamanho
    data = bytearray()
    while len(data) < msg_len:
        packet = sock.recv(msg_len - len(data))
        if not packet:
            return None
        data.extend(packet)
    return pickle.loads(data)
# ----------------------------------


print("Iniciando Servidor (Mestre)...")

# --- Buffers de Estrada (Duplo Buffer) ---
# Importa a função de inicialização do seu outro arquivo
import modelo_nagel 
estrada_atual = modelo_nagel.inicializar_estrada(ROAD_LENGTH, NUM_CARS, MAX_SPEED)
estrada_proxima = np.full_like(estrada_atual, -1)
# ----------------------------------

conexoes_workers = []
segmentos_info = []

# Divide a estrada e guarda os índices de início/fim para cada worker
indices = np.linspace(0, ROAD_LENGTH, NUM_WORKERS + 1, dtype=int)
for i in range(NUM_WORKERS):
    segmentos_info.append({'id': i, 'inicio': indices[i], 'fim': indices[i+1]})

try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen(NUM_WORKERS)
        print(f"Servidor ouvindo em {HOST}:{PORT}. Esperando {NUM_WORKERS} workers...")
        
        for i in range(NUM_WORKERS):
            conn, addr = s.accept()
            conexoes_workers.append(conn)
            print(f"Worker {i} ({addr}) conectado.")
            
            # Envia a info de configuração (qual pedaço ele vai calcular)
            config = segmentos_info[i]
            config['num_steps'] = NUM_STEPS
            config['max_speed'] = MAX_SPEED
            config['p_slow'] = P_SLOW
            config['road_length'] = ROAD_LENGTH
            send_msg(conn, config)

        print("Todos os workers conectados. Iniciando simulação.")
        
        # 3. Medição de Tempo e Execução
        start_time = time.perf_counter() # Use perf_counter para medição

        for step in range(NUM_STEPS):
            # 1. BROADCAST: Envia a estrada atual inteira para TODOS os workers
            for conn in conexoes_workers:
                send_msg(conn, estrada_atual)
            
            # 2. GATHER: Recebe o segmento atualizado de cada worker
            for i, conn in enumerate(conexoes_workers):
                # Recebe o segmento processado
                segmento_proximo = recv_msg(conn)
                
                # Monta a estrada_proxima
                inicio = segmentos_info[i]['inicio']
                fim = segmentos_info[i]['fim']
                estrada_proxima[inicio:fim] = segmento_proximo
            
            # 3. SWAP: Troca os buffers para o próximo passo
            estrada_atual = np.copy(estrada_proxima)
            estrada_proxima.fill(-1)
            
            # print(f"Passo {step+1}/{NUM_STEPS} concluído.") # Descomente para depurar

        end_time = time.perf_counter()
        total_time = end_time - start_time

        print(f"\n--- Resultado Distribuído (Mestre) ---")
        print(f"Simulação de {NUM_STEPS} passos com {NUM_WORKERS} workers concluída.")
        print(f"Tempo total de execução: {total_time:.4f} segundos")

finally:
    # Fecha conexões
    print("Encerrando conexões...")
    for conn in conexoes_workers:
        conn.close()