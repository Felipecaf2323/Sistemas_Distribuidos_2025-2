# arquivo: analise_desempenho_distribuido.py
"""
Arquivo: analise_desempenho_distribuido.py
Descrição: Executa múltiplos testes da versão distribuída (Sockets)
para gerar a tabela de desempenho (tempo × tamanho × workers).
Este script é o MESTRE e lança os workers (clientes)
automaticamente usando subprocess.
"""

import csv
import time
import numpy as np
import pickle
import struct
import socket
import subprocess # Para lançar os workers
import sys
import modelo_nagel # Para inicializar a estrada

# --- Parâmetros PADRONIZADOS (do teste mestre) ---
MAX_SPEED = 5
P_SLOW = 0.3
NUM_STEPS = 200
REPETICOES = 3
tamanhos = [1000, 5000, 10000, 20000] # Tamanhos da estrada
# Testar com mais de 6 pode ser muito lento/instável
lista_workers = [2, 4, 6] 
# ---------------------------------------------------

HOST = '127.0.0.1'
PORT = 65432

# --- Funções Auxiliares de Rede (do servidor.py) ---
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
# ----------------------------------------------------

# --- CLASSE DE SIMULAÇÃO (Encapsula a lógica de servidor.py) ---
class SimulacaoDistribuida:
    """Encapsula uma simulação distribuída completa para ser executada."""
    
    def __init__(self, road_length, num_cars, num_steps, num_workers):
        self.road_length = road_length
        self.num_cars = num_cars
        self.num_steps = num_steps
        self.num_workers = num_workers
        self.worker_processes = []
        self.conexoes_workers = []

    def _iniciar_workers(self):
        """Lança N processos 'worker.py' em background."""
        print(f"  ...Iniciando {self.num_workers} processos worker...")
        for _ in range(self.num_workers):
            # Usa sys.executable para garantir que está usando o mesmo python
            # stdout=subprocess.DEVNULL e stderr=subprocess.DEVNULL escondem a saída
            # dos workers para não poluir o terminal principal
            proc = subprocess.Popen([sys.executable, 'worker.py'],
                                    stdout=subprocess.DEVNULL, 
                                    stderr=subprocess.DEVNULL)
            self.worker_processes.append(proc)
        # Dá um tempo para os workers iniciarem e ficarem prontos
        # Pode precisar aumentar se o PC for lento
        time.sleep(2) 

    def _parar_workers(self):
        """Força o encerramento de todos os processos worker."""
        # Fecha as conexões de socket primeiro
        for conn in self.conexoes_workers:
            conn.close()
        # Manda o sinal de terminate para os processos
        for proc in self.worker_processes:
            proc.terminate() # Encerra o processo
        self.worker_processes = []
        self.conexoes_workers = []

    def run(self):
        """Inicia e cronometra a simulação."""
        
        # 1. Lança os workers em subprocessos
        self._iniciar_workers()
        
        estrada_atual = modelo_nagel.inicializar_estrada(self.road_length, self.num_cars, MAX_SPEED)
        estrada_proxima = np.full_like(estrada_atual, -1)
        
        segmentos_info = []
        indices = np.linspace(0, self.road_length, self.num_workers + 1, dtype=int)
        for i in range(self.num_workers):
            segmentos_info.append({'id': i, 'inicio': indices[i], 'fim': indices[i+1]})

        start_time = 0
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind((HOST, PORT))
                s.listen(self.num_workers)
                
                # 2. Aceita conexões dos workers
                for i in range(self.num_workers):
                    try:
                        # Define um timeout para não travar para sempre
                        s.settimeout(10.0) 
                        conn, addr = s.accept()
                        s.settimeout(None) # Remove o timeout
                        
                        self.conexoes_workers.append(conn)
                        # Envia info de configuração
                        config = segmentos_info[i]
                        config['num_steps'] = self.num_steps
                        config['max_speed'] = MAX_SPEED
                        config['p_slow'] = P_SLOW
                        config['road_length'] = self.road_length
                        send_msg(conn, config)
                    except socket.timeout:
                        print(f"  Erro: Timeout esperando pelo worker {i}. O worker.py está na pasta?")
                        self._parar_workers()
                        return None # Falha no teste
                    except Exception as e:
                        print(f"  Erro ao conectar worker {i}: {e}.")
                        self._parar_workers()
                        return None # Falha no teste

                # 3. Inicia o cronômetro (APÓS conexões)
                start_time = time.perf_counter()

                # 4. Loop de simulação (lógica do servidor)
                for _ in range(self.num_steps):
                    # Broadcast da estrada atual
                    for conn in self.conexoes_workers:
                        send_msg(conn, estrada_atual)
                    
                    # Gather dos segmentos processados
                    for i, conn in enumerate(self.conexoes_workers):
                        segmento_proximo = recv_msg(conn)
                        if segmento_proximo is None:
                            raise Exception(f"Worker {i} desconectou inesperadamente.")
                            
                        inicio = segmentos_info[i]['inicio']
                        fim = segmentos_info[i]['fim']
                        estrada_proxima[inicio:fim] = segmento_proximo
                    
                    # Swap dos buffers
                    estrada_atual = np.copy(estrada_proxima)
                    estrada_proxima.fill(-1)

                end_time = time.perf_counter()
                
        except Exception as e:
            print(f"Erro durante a execução do servidor: {e}")
            return None # Falha no teste
        finally:
            # 5. Garante que todos os workers são encerrados
            self._parar_workers()
            
        return end_time - start_time

# -----------------------------------------------------------------
# FUNÇÃO PRINCIPAL DE TESTE
# -----------------------------------------------------------------
def gerar_tabela_resultados_distribuido():
    print(f"Iniciando análise distribuída. {REPETICOES} repetições por teste.")
    print(f"Passos de simulação: {NUM_STEPS}\n")
    
    with open("resultados_distribuido.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["tamanho_estrada", "num_carros", "num_workers", "tempo_medio_s", "desvio_padrao_s"])

        for L in tamanhos:
            N = L // 5  # Ocupação de 20%

            for W in lista_workers:
                tempos = []
                print(f"Testando: Estrada={L}, Carros={N}, Workers={W}...")
                
                for r in range(REPETICOES):
                    print(f"  Repetição {r+1}/{REPETICOES}...")
                    # Cria e roda uma simulação nova
                    sim = SimulacaoDistribuida(L, N, NUM_STEPS, W)
                    tempo = sim.run()
                    
                    if tempo is not None:
                        tempos.append(tempo)
                    else:
                        print("  Falha na repetição.")
                
                if tempos: # Só calcula se os testes funcionaram
                    media = np.mean(tempos)
                    desvio = np.std(tempos)
                    
                    writer.writerow([L, N, W, round(media, 4), round(desvio, 4)])
                    print(f"  -> Média={media:.4f}s, Desvio={desvio:.4f}s")
                else:
                    writer.writerow([L, N, W, -1, -1]) # Indica falha
                    print("  -> Falha em todas as repetições.")

    print("\nTabela salva em resultados_distribuido.csv ✅")


if __name__ == "__main__":
    gerar_tabela_resultados_distribuido()