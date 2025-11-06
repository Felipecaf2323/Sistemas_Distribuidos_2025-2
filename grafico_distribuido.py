# arquivo: graficos_distribuido.py
import pandas as pd
import matplotlib.pyplot as plt

# Carrega os dados
try:
    df = pd.read_csv("resultados_distribuido.csv")
except FileNotFoundError:
    print("Arquivo 'resultados_distribuido.csv' não encontrado.")
    print("Execute 'analise_desempenho_distribuido.py' primeiro.")
    exit()

# --- Gráfico 1: Desempenho vs. Tamanho do Problema ---
# (X = Tamanho da Estrada, Y = Tempo, Linhas = N° de Workers)
plt.figure(figsize=(10, 6))
# Loop pela coluna 'num_workers' em vez de 'num_threads'
for n_workers in df['num_workers'].unique():
    df_subset = df[df['num_workers'] == n_workers]
    plt.plot(df_subset["tamanho_estrada"], df_subset["tempo_medio_s"], marker='o', label=f'{n_workers} Workers')

plt.xlabel("Tamanho da Estrada (Nº de Células)")
plt.ylabel("Tempo Médio de Execução (s)")
plt.title("Desempenho Distribuído vs. Tamanho do Problema")
plt.legend(title="Nº de Workers")
plt.grid(True, which='both', linestyle='--')
plt.savefig("grafico_distribuido_desempenho.png")
print("Gráfico 'grafico_distribuido_desempenho.png' salvo.")

# --- Gráfico 2: Escalabilidade vs. N° de Workers ---
# (X = N° de Workers, Y = Tempo, Linhas = Tamanho da Estrada)
plt.figure(figsize=(10, 6))
for tamanho in df['tamanho_estrada'].unique():
    df_subset = df[df['tamanho_estrada'] == tamanho]
    # Plota 'num_workers' no eixo X
    plt.plot(df_subset["num_workers"], df_subset["tempo_medio_s"], marker='o', label=f'{tamanho} Células')

plt.xlabel("Número de Workers (Sockets)")
plt.ylabel("Tempo Médio de Execução (s)")
plt.title("Escalabilidade Distribuída (Tempo vs. N° de Workers)")
plt.legend(title="Tamanho da Estrada")
plt.grid(True, which='both', linestyle='--')
# Define os "ticks" do eixo X para serem exatamente os valores que testamos
plt.xticks(df['num_workers'].unique())
plt.savefig("grafico_distribuido_escalabilidade.png")
print("Gráfico 'grafico_distribuido_escalabilidade.png' salvo.")

# Mostra os gráficos
print("Exibindo gráficos...")
plt.show()