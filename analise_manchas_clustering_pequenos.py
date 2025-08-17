#BIBLIOTECAS
import openpyxl
import os
import pandas as pd
import matplotlib.pyplot as plt 
import matplotlib.ticker as mtick
import mplcursors
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

#CÓDIGO
#Puxa o arquivo excel
arquivo_excel = '' #localização da tabela entre ''
df = pd.read_excel(arquivo_excel)

periodo = #período, caso não seja necessário, coloque período = 1

df['Long(deg)'] = pd.to_numeric(df['Longitude(deg)'], errors='coerce')
df['Tempo'] = pd.to_numeric(df['Tempo (dias)'], errors='coerce')

df = df.dropna(subset=['Long(deg)', 'Tempo'])


print("------------------------------------------------")


#GRÁFICOS
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6))
fig.patch.set_facecolor('black')


#Gráfico de todos os dados (ax1)-------------------------------------------------------------------------------------
#Montagem e ajuste do gráfico
ax1.scatter(df['Long(deg)'], df['Tempo'], color='#50ff32', s=15) 
ax1.set_title('Dados', color='white') #altere o título do gráfico conforme a estrela a ser analisada
ax1.set_xlabel('Longitude (deg)', color='white')
ax1.set_ylabel('Tempo (dias)', color='white')
ax1.set_facecolor('black')
ax1.spines['left'].set_color('white')
ax1.spines['bottom'].set_color('white')

for spine in ax1.spines.values():
    spine.set_edgecolor('white')

ax1.tick_params(axis='x', colors='white')
ax1.tick_params(axis='y', colors='white')

leg1 = ax1.legend(facecolor='black', edgecolor='white')
for text in leg1.get_texts():
    text.set_color('white')

ax1.set_xlim(-200, 200)

#Gráfico de Clustering (ax2)-------------------------------------------------------------------------------------
#Dados do gráfico

df['Tempo_ajustado'] = df['Tempo']

dados_cluster = df[['Long(deg)', 'Tempo_ajustado']].values


#Montagem e ajuste do gráfico
data = df[['Long(deg)', 'Tempo_ajustado']].values

melhor_seed = None
melhor_media = float('inf')
melhor_kmeans = None
melhor_labels = None
melhor_centroides = None

for seed in range(1000): #é possivel alterar a quantidade de seeds a serem testadas
    kmeans_temp = KMeans(n_clusters=N, random_state=seed) #substitua N pelo número de clusters desejado
    labels_temp = kmeans_temp.fit_predict(dados_cluster)
    kmeans_temp.fit(data)
    df['Cluster'] = labels_temp

    clusters_info_temp = {}
    for cluster_id in np.unique(labels_temp):
        cluster_points_y = df['Tempo_ajustado'].values[labels_temp == cluster_id]
        if len(cluster_points_y) >= 3:
            min_y = np.min(cluster_points_y)
            max_y = np.max(cluster_points_y)
            tempo_total = max_y - min_y
            clusters_info_temp[cluster_id] = tempo_total

    if clusters_info_temp:
        media_temp = np.mean(list(clusters_info_temp.values()))
        if media_temp < melhor_media:
            melhor_media = media_temp
            melhor_seed = seed
            melhor_kmeans = kmeans_temp
            melhor_labels = labels_temp
            melhor_centroides = kmeans_temp.cluster_centers_

print(f"Melhor random_state encontrado: {melhor_seed} com média de tempo de vida = {melhor_media:.3f} dias")
print("------------------------------------------------")

# Usa os valores do melhor clustering
kmeans = melhor_kmeans
cluster_labels = melhor_labels
centroides = melhor_centroides


cluster_labels = kmeans.labels_
centroides = kmeans.cluster_centers_

scatter = ax2.scatter(data[:, 0], data[:, 1], c=cluster_labels, cmap='viridis', s=15)
ax2.scatter(centroides[:, 0], centroides[:, 1], marker='x', color='red', s=30, label='Centroides')

ax2.set_title('Gráfico Clustering K-Means', color='white')
ax2.set_xlabel('Longitude (deg)', color='white')
ax2.set_ylabel('Tempo (dias)', color='white')
ax2.set_facecolor('black')
ax2.spines['left'].set_color('white')
ax2.spines['bottom'].set_color('white')

for spine in ax2.spines.values():
    spine.set_edgecolor('white')

ax2.tick_params(axis='x', colors='white')
ax2.tick_params(axis='y', colors='white')

ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda val, _: f'{val * periodo:.1f}'))

plt.autoscale()

leg2 = ax2.legend(facecolor='black', edgecolor='white')
for text in leg2.get_texts():
    text.set_color('white')

#Informações dos clusters
#Identifica extremos verticais e contagem por cluster
clusters_info = {}
for cluster_id in np.unique(cluster_labels):
    #Filtra pontos do cluster atual
    cluster_points_y = df['Tempo_ajustado'].values[labels_temp == cluster_id]
    
    #Calcula extremos e contagem
    min_y = np.min(cluster_points_y)
    max_y = np.max(cluster_points_y)
    count = len(cluster_points_y)
    tempo_total = round(max_y - min_y, 3)
    
    #Salva informações
    clusters_info[cluster_id] = {
        "min_y": min_y,
        "max_y": max_y,
        "count": count,
        "tempo_total": tempo_total
    }

#Exibe informações dos clusters no terminal
print("Informações dos Clusters:")
for cluster_id, info in clusters_info.items():
    if info["count"] >= 3:  # Filtra clusters com pelo menos 3 pontos
        print(f"Cluster {cluster_id}:")
        print(f"  Número de pontos: {info['count']}")
        print(f"  Min e Máx no eixo Y: ({info['min_y']}, {info['max_y']}); Tempo total: {info['tempo_total']} dias")


#Torna o gráfico interativo
cursor2 = mplcursors.cursor(scatter, hover=True)

#Configura o texto exibido ao passar o mouse sobre os pontos
@cursor2.connect("add")
def on_add(sel):
    cluster_id = cluster_labels[sel.index]  #Obtem o cluster do ponto
    sel.annotation.set_text(f"Cluster {cluster_id}\nX: {data[sel.index, 0]:.2f}\nY: {data[sel.index, 1]:.2f}")
    sel.annotation.get_bbox_patch().set(fc="white", alpha=0.8)

ax2.set_xlim(-200, 200)

#Histograma (ax3)-------------------------------------------------------------------------------------
#Dados do gráfico
#Filtra clusters com no mínimo 4 pontos
valid_clusters = {
    cluster_id: info["tempo_total"]
    for cluster_id, info in clusters_info.items()
    if info["count"] >= 3
}

#IDs e tempos totais dos clusters válidos
cluster_ids = list(valid_clusters.keys())
cluster_lifetimes = list(valid_clusters.values())
cluster_lifetimes = [tempo * periodo for tempo in cluster_lifetimes]

#Calcula a média e o desvio padrão
media_tempo = np.mean(cluster_lifetimes)
desvio_padrao = np.std(cluster_lifetimes)


#Montagem e ajuste do gráfico
bars = ax3.bar(cluster_ids, cluster_lifetimes, color='skyblue', edgecolor='black')

#Adiciona as linhas de média e desvio padrão
ax3.axhline(media_tempo, color='red', linestyle='--', linewidth=2, label=f'Média: {media_tempo:.3f} dias')
ax3.axhline(media_tempo + desvio_padrao, color='orange', linestyle='--', linewidth=2, label=f'Desvio Padrão Superior: {media_tempo + desvio_padrao:.3f} dias')
ax3.axhline(media_tempo - desvio_padrao, color='orange', linestyle='--', linewidth=2, label=f'Desvio Padrão Inferior: {media_tempo - desvio_padrao:.3f} dias')

ax3.set_title('Tempo Total de Vida dos Clusters', fontsize=14, color='white')
ax3.set_xlabel('ID do Cluster', fontsize=12, color='white')
ax3.set_ylabel('Tempo Total de Vida (dias)', fontsize=12, color='white')
ax3.set_xticks(cluster_ids)
ax3.grid(axis='y', linestyle='--', alpha=0.7)
ax3.set_facecolor('black')
ax3.spines['left'].set_color('white')
ax3.spines['bottom'].set_color('white')

for spine in ax3.spines.values():
    spine.set_edgecolor('white')

ax3.tick_params(axis='x', colors='white')
ax3.tick_params(axis='y', colors='white')


leg3 = ax3.legend(facecolor='black', edgecolor='white')
for text in leg3.get_texts():
    text.set_color('white')


#Torna o gráfico interativo
cursor3 = mplcursors.cursor(bars, hover=True)

#Configura o texto exibido ao passar o mouse sobre os pontos
@cursor3.connect("add")
def on_add_bar(sel):
    bar_index = sel.index
    cluster_id = cluster_ids[bar_index]
    lifetime = cluster_lifetimes[bar_index]
    sel.annotation.set_text(f"Cluster {cluster_id}\nTempo Total: {lifetime:.3f} dias")
    sel.annotation.get_bbox_patch().set(fc="white", alpha=0.8)

#Ajusta o espaçamento entre os gráficos
plt.tight_layout()

#Plota os gráficos
plt.show()