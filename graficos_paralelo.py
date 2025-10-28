# arquivo: graficos_paralelo.py
import pandas as pd
import matplotlib.pyplot as plt

# Carrega os dados
try:
    df = pd.read_csv("resultados_paralelo.csv")
except FileNotFoundError:
    print("Arquivo 'resultados_paralelo.csv' não encontrado.")
    print("Execute 'analise_desempenho_paralelo.py' primeiro.")
    exit()

# --- Gráfico 1: Desempenho vs. Tamanho do Problema ---
# (X = Tamanho da Estrada, Y = Tempo, Linhas = N° de Threads)
plt.figure(figsize=(10, 6))
for n_threads in df['num_threads'].unique():
    df_subset = df[df['num_threads'] == n_threads]
    plt.plot(df_subset["tamanho_estrada"], df_subset["tempo_medio_s"], marker='o', label=f'{n_threads} Threads')

plt.xlabel("Tamanho da Estrada (Nº de Células)")
plt.ylabel("Tempo Médio de Execução (s)")
plt.title("Desempenho Paralelo vs. Tamanho do Problema")
plt.legend(title="Nº de Threads")
plt.grid(True, which='both', linestyle='--')
plt.savefig("grafico_paralelo_desempenho.png")
print("Gráfico 'grafico_paralelo_desempenho.png' salvo.")

# --- Gráfico 2: Escalabilidade vs. N° de Threads ---
# (X = N° de Threads, Y = Tempo, Linhas = Tamanho da Estrada)
plt.figure(figsize=(10, 6))
for tamanho in df['tamanho_estrada'].unique():
    df_subset = df[df['tamanho_estrada'] == tamanho]
    plt.plot(df_subset["num_threads"], df_subset["tempo_medio_s"], marker='o', label=f'{tamanho} Células')

plt.xlabel("Número de Threads")
plt.ylabel("Tempo Médio de Execução (s)")
plt.title("Escalabilidade Paralela (Tempo vs. N° de Threads)")
plt.legend(title="Tamanho da Estrada")
plt.grid(True, which='both', linestyle='--')
# Define os "ticks" do eixo X para serem exatamente os valores que testamos
plt.xticks(df['num_threads'].unique())
plt.savefig("grafico_paralelo_escalabilidade.png")
print("Gráfico 'grafico_paralelo_escalabilidade.png' salvo.")

# Mostra os gráficos (opcional, pode remover se não quiser)
plt.show()