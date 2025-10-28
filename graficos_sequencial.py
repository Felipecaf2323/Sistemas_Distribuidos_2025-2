import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("resultados_seq.csv")
plt.plot(df["tamanho_estrada"], df["tempo_medio_s"], marker='o')
plt.xlabel("Tamanho da Estrada")
plt.ylabel("Tempo Médio (s)")
plt.title("Desempenho - Versão Sequencial")
plt.grid(True)
plt.show()
