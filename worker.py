# arquivo: worker.py
"""
Worker (Escravo) para a simulação de tráfego distribuída.
Conecta-se ao servidor, recebe a estrada inteira, calcula seu
segmento e o envia de volta.
"""
import socket
import numpy as np
import pickle
import struct

HOST = '127.0.0.1' # IP do Servidor
PORT = 65432
# ----------------------------------

# --- Funções Auxiliares de Rede ---
# (Idênticas às do servidor)
def send_msg(sock, msg):
    """ Envia uma mensagem pickle prefixando com seu tamanho."""
    msg_pickle = pickle.dumps(msg)
    msg_len = struct.pack('I', len(msg_pickle))
    sock.sendall(msg_len + msg_pickle)

def recv_msg(sock):
    """ Recebe uma mensagem pickle lendo primeiro o seu tamanho."""
    header = sock.recv(4)
    if not header:
        return None
    msg_len = struct.unpack('I', header)[0]
    
    data = bytearray()
    while len(data) < msg_len:
        packet = sock.recv(msg_len - len(data))
        if not packet:
            return None
        data.extend(packet)
    return pickle.loads(data)
# ----------------------------------

# -----------------------------------------------------------------
# LÓGICA DE ATUALIZAÇÃO (Trazida de paralelo.py)
# Esta é a função que aplica as 4 regras para 1 carro
# -----------------------------------------------------------------
def atualizar_carro_distribuido(i, road_read, road_write, road_length, max_speed, p_slow, offset):
    """
    Aplica as 4 regras de NaSch para o carro na posição 'i' da 'road_read'
    e escreve o resultado na 'road_write' (que é um segmento).
    """
    
    # Verifica se há um carro nesta célula
    if road_read[i] != -1:
        
        speed = road_read[i]
        
        # Regra 1: Aceleração
        if speed < max_speed:
            speed += 1
        
        # Regra 2: Desaceleração (Evitar Colisão)
        # Lê da 'road_read' inteira (aqui está a mágica!)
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
        
        # Escreve o resultado no 'road_write' (o segmento)
        # SÓ escreve se a nova posição AINDA estiver neste segmento
        if offset <= new_position < (offset + len(road_write)):
            road_write[new_position - offset] = speed
# ----------------------------------


try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print("Worker: Conectando ao servidor...")
        s.connect((HOST, PORT))
        print("Worker: Conectado.")
        
        # 1. Recebe a configuração inicial
        config = recv_msg(s)
        if config is None:
            raise Exception("Não recebeu configuração do servidor.")
            
        my_id = config['id']
        inicio = config['inicio']
        fim = config['fim']
        num_steps = config['num_steps']
        max_speed = config['max_speed']
        p_slow = config['p_slow']
        road_length = config['road_length']
        
        tamanho_segmento = fim - inicio
        
        print(f"Worker {my_id}: Responsável pelo segmento [{inicio}:{fim}]")

        # 2. Loop principal de trabalho
        for step in range(num_steps):
            # 1. Recebe a estrada inteira do servidor
            estrada_atual = recv_msg(s)
            if estrada_atual is None:
                print(f"Worker {my_id}: Servidor desligou (passo {step}).")
                break

            # 2. Prepara o buffer de escrita (o segmento)
            meu_segmento_proximo = np.full(tamanho_segmento, -1, dtype=int)
            
            # 3. Calcula o novo estado APENAS para o seu segmento
            for i in range(inicio, fim):
                atualizar_carro_distribuido(
                    i, 
                    estrada_atual,      # Lê da estrada inteira
                    meu_segmento_proximo, # Escreve no segmento local
                    road_length,
                    max_speed, 
                    p_slow,
                    inicio # Offset para calcular o índice de escrita
                )

            # 4. Envia o segmento processado de volta
            send_msg(s, meu_segmento_proximo)
            
        print(f"Worker {my_id}: Simulação concluída. Encerrando.")

except ConnectionRefusedError:
    print("Worker: Erro! Não foi possível conectar ao servidor. Ele está rodando?")
except Exception as e:
    print(f"Worker: Erro inesperado: {e}")