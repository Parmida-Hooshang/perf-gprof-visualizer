import networkx
import matplotlib.pyplot as plt
from collections import deque

COLORS = [
        'lightcoral',
        'lightgreen', 
        'lightpink',
        'lime',
        'lightblue',
        'lightyellow',
        'lightgray',
        'orange',
        'cyan',
        'yellow',
        'magenta'
    ]


def write_input(n, input_data):
    with open('input.txt', 'w') as file:
        file.write(str(n) + '\n')
        for x in input_data:
            file.write(str(x) + ' ')
        file.write('\n')


def create_call_graph(gprof_file_path, destination_path, id):
    with open(gprof_file_path, 'r') as f:
        lines = f.readlines()
    
    graph = dict()
    node_data = dict()
    flag = False
    parent = 0
    upper = list()

    for line in lines:
        line = [part.strip() for part in line.strip().split() if part.strip() != '']
        if line == []:
            continue
        
        if line[0] == 'Index' and line[1] == 'by':
            break

        if line[0][0] == '-':
            flag = False
            continue

        if not (line[0][0].isdigit() or line[0][0] == '['):
            continue

        node = int(line[-1][1:-1])
        if flag:
            if parent in graph.keys():
                graph[parent].append(node)
            else:
                graph[parent] = [node]
            continue
            

        if line[0][0] == '[':
            node = int(line[0][1:-1])
            time = float(line[2])
            percentage = float(line[1])

            name = line[-2]
                
            node_data[node] = (name, time, percentage)
            parent = node
            flag = True

            for par in upper:
                if par in graph.keys():
                    graph[par].append(node)
                else:
                    graph[par] = [node]

            upper = list()
        
        else:
            if node not in node_data.keys():
                name = line[-2]
                node_data[node] = (name, 0.0, 0.0)
            upper.append(node)

    draw_call_graph(graph, node_data, destination_path, id)


def draw_call_graph(graph, node_data, destination_path, id):
    G = networkx.DiGraph()

    keys = node_data.keys()
    mark = dict()
    for x in keys:
        mark[x] = False

    for i in keys:
        if not mark[i]:
            queue = deque([i])
            while queue:
                node = queue.popleft()
                mark[node] = True
                if node in graph:
                    for v in graph[node]:
                        G.add_edge(node, v)
                        if not mark[v]:
                            queue.append(v)

    plt.figure(figsize=(24, 24))
    
    pos = networkx.spring_layout(G, k=3, iterations=50)
    
    node_colors = {node: COLORS[i % len(COLORS)] for i, node in enumerate(G.nodes())}
    
    networkx.draw_networkx_nodes(G, pos, 
                          node_color=[node_colors.get(node, 'lightblue') for node in G.nodes()],
                          node_size=7000,
                          edgecolors='black')
    
    networkx.draw_networkx_edges(G, pos, arrows=True, edge_color='gray', 
                          arrowstyle='->', arrowsize=100, width=5)
    
    labels = {}
    for node in G.nodes():
        if node in node_data:
            name, time, percentage = node_data[node]
            labels[node] = f"{name}\n{time}\n{percentage}"
        else:
            labels[node] = str(node)

    networkx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold')
    
    plt.title(f'Call Graph: {id}')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(destination_path + f'/{id}.png', dpi=300, bbox_inches='tight')


