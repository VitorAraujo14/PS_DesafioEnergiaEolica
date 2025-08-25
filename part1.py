import pandas as pd
import matplotlib.pyplot as plt
from datetime import timedelta

# ==============================================================================
# PARTE 1: COMBINAR OS TRÊS ARQUIVOS
# ==============================================================================

# Lista com os nomes dos arquivos
file_list = [
    'Status_Kelmarsh_6_2019-01-01_-_2020-01-01_233.csv',
    'Status_Kelmarsh_6_2020-01-01_-_2021-01-01_233.csv',
    'Status_Kelmarsh_6_2021-01-01_-_2022-01-01_233.csv'
]
dataframes = []

print("--- Etapa 1: Lendo e Combinando Arquivos ---")
try:
    for file in file_list:
        df = pd.read_csv(file, comment='#', low_memory=False)
        dataframes.append(df)
        print(f"- Arquivo '{file}' lido com sucesso ({len(df)} linhas).")

    df_combined = pd.concat(dataframes, ignore_index=True)
    print(f"\nArquivos combinados! Total de {len(df_combined)} linhas.")

    # ==============================================================================
    # PARTE 2: GERAR O GRÁFICO DE CAUSAS DE PARADA (GERAL)
    # ==============================================================================
    
    print("\n--- Etapa 2: Gerando Gráfico de Causas de Parada (2019-2021) ---")
    df_stop_geral = df_combined[df_combined['Status'] == 'Stop'].copy()
    stop_causes = df_stop_geral['Message'].value_counts()
    
    top_n = 7
    if len(stop_causes) > top_n:
        pie_data = stop_causes.head(top_n).copy()
        pie_data['Outros'] = stop_causes.iloc[top_n:].sum()
    else:
        pie_data = stop_causes

    plt.figure(figsize=(12, 8))
    wedges, texts, autotexts = plt.pie(pie_data, autopct=lambda p: f'{p:.1f}%' if p > 4 else '',
                                       startangle=140, textprops=dict(color="white"))
    plt.legend(wedges, pie_data.index, title="Causas de Parada",
               loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
    plt.title('Principais Causas de Parada (Período 2019-2021) - Usina T6')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig('T6_pizza.png')
    print("Gráfico de pizza salvo com sucesso.")

    # ==============================================================================
    # PARTE 3: CALCULAR A DISPONIBILIDADE GERAL (2019-2021)
    # ==============================================================================

    print("\n--- Etapa 3: Calculando Disponibilidade Geral (2019-2021) ---")
    total_days_geral = 365 + 366 + 365
    tempo_total_geral = timedelta(days=total_days_geral)
    df_stop_geral['Duration_td'] = pd.to_timedelta(df_stop_geral['Duration'], errors='coerce')
    df_stop_geral.dropna(subset=['Duration_td'], inplace=True)
    tempo_de_stop_geral = df_stop_geral['Duration_td'].sum()
    disponibilidade_geral = ((tempo_total_geral - tempo_de_stop_geral) / tempo_total_geral) * 100
    print(f"Disponibilidade Geral (2019-2021): {disponibilidade_geral:.2f}%")

    # ==============================================================================
    # PARTE 4: CALCULAR A DISPONIBILIDADE ANUAL
    # ==============================================================================
    
    print("\n--- Etapa 4: Calculando Disponibilidade Anual ---")
    df_combined['Timestamp start'] = pd.to_datetime(df_combined['Timestamp start'], errors='coerce')
    df_combined.dropna(subset=['Timestamp start'], inplace=True)
    df_combined['Year'] = df_combined['Timestamp start'].dt.year
    anos_unicos = sorted(df_combined['Year'].unique())

    for ano in anos_unicos:
        df_ano = df_combined[df_combined['Year'] == ano]
        
        total_days_ano = 366 if ano % 4 == 0 and (ano % 100 != 0 or ano % 400 == 0) else 365
        tempo_total_anual = timedelta(days=total_days_ano)
        
        df_stop_ano = df_ano[df_ano['Status'] == 'Stop'].copy()
        df_stop_ano['Duration_td'] = pd.to_timedelta(df_stop_ano['Duration'], errors='coerce')
        df_stop_ano.dropna(subset=['Duration_td'], inplace=True)
        tempo_de_stop_anual = df_stop_ano['Duration_td'].sum()
        
        disponibilidade_anual = ((tempo_total_anual - tempo_de_stop_anual) / tempo_total_anual) * 100
        print(f"Disponibilidade para o ano de {ano}: {disponibilidade_anual:.2f}%")

except FileNotFoundError as e:
    print(f"\nERRO: Arquivo não encontrado: {e.filename}")
except Exception as e:
    print(f"\nOcorreu um erro inesperado: {e}")