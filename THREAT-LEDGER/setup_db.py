import sqlite3

import pandas as pd

# Carrega o CSV
df = pd.read_csv("data/cyber_threats.csv")

# Padroniza nomes de colunas para facilitar no SQL (ex: "Attack Type" -> "attack_type")
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace("(", "", regex=False)
    .str.replace(")", "", regex=False)
    .str.replace("$", "", regex=False)
)

# Cria o banco SQLite e salva a tabela
conn = sqlite3.connect("data/cyber.db")
df.to_sql("threats", conn, if_exists="replace", index=False)
conn.close()

print("Banco criado com sucesso! Colunas disponíveis:")
print(list(df.columns))
