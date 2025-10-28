"""
Arquivo: modelo_nagel.py
Descrição: Contém a lógica central e as regras do modelo de tráfego
de Nagel-Schreckenberg. Este arquivo é importado pelas
diferentes implementações (sequencial, paralela, etc.).
"""

import numpy as np

def inicializar_estrada(road_length, num_cars, max_speed):
    """
    Cria a estrada inicial com carros em posições e velocidades aleatórias.

    Argumentos:
    road_length -- O número total de células na estrada.
    num_cars -- O número de carros a serem colocados na estrada.
    max_speed -- A velocidade máxima que qualquer carro pode atingir.

    Retorna:
    Um array numpy representando a estrada.
    -1 indica uma célula vazia.
    Um valor >= 0 indica um carro com aquela velocidade.
    """
    
    # Cria uma estrada vazia
    road = np.full(road_length, -1, dtype=int)
    
    # Escolhe posições aleatórias para os carros, sem reposição
    car_positions = np.random.choice(road_length, num_cars, replace=False)
    
    # Atribui velocidades iniciais aleatórias (0 a max_speed)
    initial_speeds = np.random.randint(0, max_speed + 1, num_cars)
    
    # Coloca os carros com suas velocidades na estrada
    road[car_positions] = initial_speeds
    
    return road

def update_road_sequencial(road, max_speed, p_slow):
    """
    Executa um passo (iteração) da simulação de forma sequencial.
    Aplica as 4 regras de NaSch para cada carro.

    Argumentos:
    road -- O array numpy do estado atual da estrada.
    max_speed -- A velocidade máxima permitida.
    p_slow -- A probabilidade (0.0 a 1.0) de um carro desacelerar aleatoriamente.

    Retorna:
    Um novo array numpy representando a estrada após 1 passo de tempo.
    """
    
    road_length = len(road)
    # Cria a nova estrada vazia que será preenchida
    new_road = np.full_like(road, -1)
    
    # Itera por cada célula da estrada atual
    for i in range(road_length):
        
        # Verifica se há um carro nesta célula
        if road[i] != -1:
            
            # Pega a velocidade atual do carro
            speed = road[i]
            
            # --- Aplicação das 4 Regras ---

            # Regra 1: Aceleração
            if speed < max_speed:
                speed += 1
            
            # Regra 2: Desaceleração (Evitar Colisão)
            # Calcula a distância até o próximo carro
            distance = 1
            # Procura à frente até encontrar um carro ou atingir a 'speed'
            while distance <= speed and road[(i + distance) % road_length] == -1:
                distance += 1
            
            # A distância real é 'distance - 1' células vazias
            distance -= 1 
            speed = min(speed, distance)
            
            # Regra 3: Aleatorização
            if speed > 0 and np.random.rand() < p_slow:
                speed -= 1
                
            # Regra 4: Movimento
            # Calcula a nova posição e coloca o carro lá na new_road
            new_position = (i + speed) % road_length
            new_road[new_position] = speed
            
    # Retorna o estado completamente atualizado
    return new_road