# arquivo: gerar_graficos_finais.py
"""
Arquivo: gerar_graficos_finais.py
Descrição: Lê TODOS os arquivos .csv (sequencial, paralelo, distribuído)
e gera os gráficos comparativos finais para a apresentação.
"""

import pandas as pd
import matplotlib.pyplot as plt

def carregar_dados():
    """Carrega os 3 CSVs de resultados."""
    try:
        df_seq = pd.read_csv("resultados_sequencial.csv")
        df_par = pd.read_csv("resultados_paralelo.csv")
        df_dist = pd.read_csv("resultados_distribuido.csv")
        return df_seq, df_par, df_dist
    except FileNotFoundError as e:
        print(f"Erro: Arquivo não encontrado: {e.filename}")
        print("Certifique-se de executar 'analise_desempenho_sequencial.py',")
        print("'analise_desempenho_paralelo.py', e 'analise_desempenho_distribuido.py' primeiro.")
        return None, None, None

def gerar_grafico_comparativo(df_seq, df_par, df_dist):
    """
    Gera o gráfico principal: Desempenho vs. Tamanho do Problema.
    Compara o Sequencial vs. o MELHOR caso Paralelo vs. o MELHOR caso Distribuído.
    """
    
    # 1. Pega os dados do Sequencial (sempre "1 thread")
    df_seq_plot = df_seq.rename(columns={"num_threads": "config"})
    df_seq_plot["config"] = "Sequencial (1 Thread)"

    # 2. Encontra o melhor caso Paralelo (geralmente, o menor N de threads)
    # Agrupa por tamanho, encontra o índice do menor tempo, e pega esses dados
    idx_par = df_par.groupby("tamanho_estrada")["tempo_medio_s"].idxmin()
    df_par_best = df_par.loc[idx_par].copy()
    df_par_best["config"] = "Paralelo (Melhor caso, ex: " + str(df_par_best["num_threads"].iloc[0]) + " Threads)"
    
    # 3. Encontra o melhor caso Distribuído
    idx_dist = df_dist.groupby("tamanho_estrada")["tempo_medio_s"].idxmin()
    df_dist_best = df_dist.loc[idx_dist].copy()
    df_dist_best["config"] = "Distribuído (Melhor caso, ex: " + str(df_dist_best["num_workers"].iloc[0]) + " Workers)"

    # 4. Concatena tudo
    df_final = pd.concat([df_seq_plot, df_par_best, df_dist_best])

    # 5. Plota
    plt.figure(figsize=(12, 7))
    for config in df_final["config"].unique():
        df_subset = df_final[df_final["config"] == config]
        plt.plot(df_subset["tamanho_estrada"], df_subset["tempo_medio_s"], marker='o', label=config)
    
    plt.xlabel("Tamanho da Estrada (Nº de Células)")
    plt.ylabel("Tempo Médio de Execução (s)")
    plt.title("Comparativo de Desempenho (Sequencial vs. Paralelo vs. Distribuído)")
    plt.legend(title="Implementação")
    plt.grid(True, which='both', linestyle='--')
    plt.savefig("grafico_01_comparativo_geral.png")
    print("Gráfico 'grafico_01_comparativo_geral.png' salvo.")

def gerar_graficos_escalabilidade(df_par, df_dist):
    """
    Gera os gráficos de escalabilidade (Tempo vs. N de workers/threads)
    Lado a lado.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 7))
    fig.suptitle('Análise de Escalabilidade (Tempo vs. N° de Unidades de Processamento)', fontsize=16)

    # Gráfico 1: Escalabilidade Paralela (Threads)
    for tamanho in df_par['tamanho_estrada'].unique():
        df_subset = df_par[df_par['tamanho_estrada'] == tamanho]
        ax1.plot(df_subset["num_threads"], df_subset["tempo_medio_s"], marker='o', label=f'{tamanho} Células')
    ax1.set_xlabel("Número de Threads")
    ax1.set_ylabel("Tempo Médio de Execução (s)")
    ax1.set_title("Paralelo (Threads)")
    ax1.legend(title="Tamanho da Estrada")
    ax1.grid(True, which='both', linestyle='--')
    ax1.set_xticks(df_par['num_threads'].unique())

    # Gráfico 2: Escalabilidade Distribuída (Workers)
    for tamanho in df_dist['tamanho_estrada'].unique():
        df_subset = df_dist[df_dist['tamanho_estrada'] == tamanho]
        ax2.plot(df_subset["num_workers"], df_subset["tempo_medio_s"], marker='o', label=f'{tamanho} Células')
    ax2.set_xlabel("Número de Workers (Sockets)")
    ax2.set_ylabel("Tempo Médio de Execução (s)")
    ax2.set_title("Distribuído (Sockets)")
    ax2.legend(title="Tamanho da Estrada")
    ax2.grid(True, which='both', linestyle='--')
    ax2.set_xticks(df_dist['num_workers'].unique())

    plt.savefig("grafico_02_escalabilidade_comparativa.png")
    print("Gráfico 'grafico_02_escalabilidade_comparativa.png' salvo.")


def main():
    df_seq, df_par, df_dist = carregar_dados()
    if df_seq is not None:
        gerar_grafico_comparativo(df_seq, df_par, df_dist)
        gerar_graficos_escalabilidade(df_par, df_dist)
        plt.show() # Mostra os gráficos na tela no final

if __name__ == "__main__":
    main()