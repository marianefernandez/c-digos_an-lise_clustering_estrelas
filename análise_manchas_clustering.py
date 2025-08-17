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
script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, '') #localização da tabela entre ''

periodo = #período, caso não seja necessário, coloque período = 1

#Carrega o arquivo Excel criando um objeto com a biblioteca
workbook = openpyxl.load_workbook(file_path)

#Carrega a planilha
sheet = workbook.active

#Função para converter valores em números, i
def convert_to_number(value):
    try:
        return float(value)  #Converte para número (float)
    except (ValueError, TypeError):
        return None  #Retorna None se não puder ser convertido


#Carrega os valores das colunas A (Número da mancha), E (Longitude) e B (Tempo) em uma matriz
matrix = []
for row in range(2, sheet.max_row + 1):  #Inicia da linha 2 para ignorar o cabeçalho
    value_a = sheet[f'A{row}'].value
    value_e = convert_to_number(sheet[f'E{row}'].value)
    value_b = convert_to_number(sheet[f'B{row}'].value)
    if value_e is not None:
        matrix.append([value_a, value_e, value_b])
    

#Função para encontrar e agrupar manchas próximas usando a média dos valores agrupados
#A ideia é ir comparando duas manchas de cada vez, e usar o valor médio delas para a proxima comparação, tentando estimar o máximo possível a proximidade real
def find_groups(matrix, threshold):
    groups = []
    used = set()  #Conjunto para rastrear itens já agrupados

    def dfs(index, current_group, group_values):
        stack = [index]
        while stack:
            idx = stack.pop()
            if idx in used:
                continue
            used.add(idx)
            value_a = matrix[idx][0]
            value_e = matrix[idx][1]

            #Adiciona o novo valor ao grupo
            current_group.append(value_a)
            group_values.append(value_e)

            #Calcula a média dos valores atuais do grupo
            mean_value = sum(group_values) / len(group_values)

            #Continua a comparar com outros valores
            for j in range(len(matrix)):
                if j not in used:
                    next_value_e = matrix[j][1]
                    if abs(mean_value - next_value_e) < threshold:
                        stack.append(j) #Adiciona o novo valor ao grupo

    #Prepara os grupos para serem retornados
    for i in range(len(matrix)):
        if i not in used:
            current_group = []
            group_values = []
            dfs(i, current_group, group_values)
            if current_group:
                groups.append(current_group)

    return groups


#Define o limite para a diferença 
threshold = #É aconselhável testar diferentes valores 
#Encontra os grupos de manchas próximas
groups = find_groups(matrix, threshold)

#Ordena as listas com base no tamanho e seleciona as três maiores
maior_lista = sorted(groups, key=len, reverse=True)[:3]

#Exibe as três maiores listas
print(f"Primeiro Maior Grupo:", maior_lista[0])
print()
print(f"Segundo Maior Grupo:", maior_lista[1])
print()
print(f"Terceiro Maior Grupo:", maior_lista[2])


#Busca na planilha original as informações completas das manchas nos grupos
def buscar_linhas(group, df):

    linhas_selecionadas = []
    for valor in group:
        #Supondo que 'valor' seja o índice da linha, adicionamos 2 e buscamos a linha correspondente
        novo_indice = valor

        #Verifica se o índice existe no DataFrame
        if novo_indice < len(df):
            linha = df.iloc[novo_indice]  #Busca a linha correspondente
            linhas_selecionadas.append(linha)
        else:
            print(f"Índice {novo_indice} fora do alcance do DataFrame.")
    
    return linhas_selecionadas

print("------------------------------------------------")


#GRÁFICOS
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6))
fig.patch.set_facecolor('black')


#Gráfico de Maiores Grupos (ax1)-------------------------------------------------------------------------------------
#Dados primeiro grupo
primeira_lista=maior_lista[0]
x1 = [matrix[i][1] for i in primeira_lista]
y1 = [matrix[i][2] for i in primeira_lista]

#Dados segundo grupo
segunda_lista=maior_lista[1]
x2 = [matrix[i][1] for i in segunda_lista]  
y2 = [matrix[i][2] for i in segunda_lista] 

#Dados terceiro grupo
terceira_lista=maior_lista[2]
x3 = [matrix[i][1] for i in terceira_lista]  
y3 = [matrix[i][2] for i in terceira_lista] 

#Montagem e ajuste do gráfico
ax1.scatter(x1, y1, color='#50ff32', label='Primeiro Maior Grupo', s=15) 
ax1.scatter(x2, y2, color='#50ff32', label='Segundo Maior Grupo', s=15)
ax1.scatter(x3, y3, color='#50ff32', label='Terceiro Maior Grupo', s=15)

ax1.set_title('Dados dos Maiores Grupos', color='white') #altere o título do gráfico conforme a estrela a ser analisada
ax1.set_xlabel('Longitude (deg)', color='white')
ax1.set_ylabel('Tempo (dias)', color='white')
ax1.set_facecolor('black')
ax1.spines['left'].set_color('white')
ax1.spines['bottom'].set_color('white')

for spine in ax1.spines.values():
    spine.set_edgecolor('white')

ax1.tick_params(axis='x', colors='white')
ax1.tick_params(axis='y', colors='white')

ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda val, _: f'{val * periodo:.1f}'))

ax1.set_xlim(-200, 200)

#Gráfico de Clustering (ax2)-------------------------------------------------------------------------------------
#Dados do gráfico
x = np.array(x1 + x2 + x3)
y = np.array(y1 + y2 + y3)
scaled_y = y  #caso sejá necessário escalonar o eixo y, utilize está linha para isso

#Montagem e ajuste do gráfico
data = np.array(list(zip(x, scaled_y)))

melhor_seed = None
melhor_media = float('inf')
melhor_kmeans = None
melhor_labels = None
melhor_centroides = None

for seed in range(1000): #é possivel alterar a quantidade de seeds a serem testadas
    kmeans_temp = KMeans(n_clusters=N, random_state=seed) #substitua N pelo número de clusters desejado
    kmeans_temp.fit(data)
    labels_temp = kmeans_temp.labels_

    clusters_info_temp = {}
    for cluster_id in np.unique(labels_temp):
        cluster_points_y = y[labels_temp == cluster_id]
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
    cluster_points_y = y[cluster_labels == cluster_id]
    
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

ax2.set_xlim(-180, 180)

#Histograma (ax3)-------------------------------------------------------------------------------------
#Dados do gráfico
#Filtra clusters com no mínimo 3 pontos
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