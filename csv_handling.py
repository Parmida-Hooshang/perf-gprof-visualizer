import pandas
import matplotlib.pyplot as plt
import seaborn as sns
import os


def csv_initialize(file_name):
    with open(file_name, 'w') as out:
        out.write('sample time, cycles, frequency, instructions, IPC, cache references, cache misses, miss percentage, branch instructions, branch misses, branch miss prediction percentage, faults, context switches, LLC load misses, LLC store misses, dTLB load misses, dTLB store misses, elapsed time, CPU time, I/O time,\n')


def add_csv_row(file, output_name, id):
    buffer = id + ', '
    lines = file.readlines()

    for line in lines:
        line = line.strip().split()

        if line == [] or 'atom' in line[1] or 'msec' in line[1]:
            continue

        if '<not' in line[0] and (len(line) > 2 and ('atom' in line[2] or 'msec' in line[2])):
            continue

        if '<not' in line[0]:
            buffer += '0, '

            if 'cycle' in line[2]:
                buffer += '0' + 'GHz' + ', '

            elif 'instructions' in line[2] and '-instructions' not in line[2]:
                buffer += '0' + ', '
            
            elif 'cache-miss' in line[2] or 'branch-miss' in line[2]:
                buffer += '0%' + ', '

            continue
        

        if line[0].replace(',', '').replace('.', '').isnumeric():
            line[0] = line[0].replace(',', "'")
            buffer += line[0] + ', '

            if 'cycle' in line[1]:
                buffer += line[3] + line[4] + ', '

            elif ('instructions' in line[1] and '-instructions' not in line[1]) or 'cache-miss' in line[1] or 'branch-miss' in line[1]:
                buffer += line[3] + ', '

            elif len(line) > 2 and 'user' in line[2]:
                cpu = line[0]
            
            elif len(line) > 2 and 'sys' in line[2]:
                io = line[0]
        
    
    with open(output_name, 'a') as out:
        out.write(buffer + '\n')
    
    return float(cpu), float(io), buffer.split(', ')


def add_csv_average_row(average, output_name):
    buffer = ''
    for item in average:
        buffer += item + ', '
    
    with open(output_name, 'a') as out:
        out.write(buffer + '\n')


def draw_graph(csv_file_path, output_dir):
    csv_file = pandas.read_csv(csv_file_path)
    csv_file.columns = [col.strip().rstrip(',') for col in csv_file.columns]
    csv_file = csv_file.dropna(how='all')
    
    os.makedirs(output_dir, exist_ok=True)
    
    metrics = [col for col in csv_file.columns[:-1] if col != 'sample-time']
    
    for metric in metrics:
        values = []
        for val in csv_file[metric]:
            val = str(val).strip()
            val = val.replace("'", "").replace('GHz', '').replace('%', '')
            if isinstance(val, str):
                clean_val = val.replace("'", "").replace('GHz', '').replace('%', '')
                try:
                    values.append(float(clean_val))
                except:
                    values.append(0)
            else:
                values.append(float(val))

        plt.figure(figsize=(10, 6))
        
        x_labels = [f'Sample {i+1}' for i in range(len(csv_file))]
        
        plt.plot(x_labels, values, marker='o', linewidth=2, markersize=6, color="#2E718B", label=metric)
        
        plt.title(f'{metric}', fontsize=14, fontweight='bold')
        plt.xlabel('Sample Number', fontsize=11)
        plt.ylabel('Value', fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        safe_metric_name = metric.replace('/', '_').replace(' ', '_').replace('-', '_')
        filename = f"{output_dir}/{safe_metric_name}.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Saved: {filename}")


def draw_table(csv_file_path, output_dir, table_type):
    output_file = output_dir + f'/{table_type}-table.png'
    
    csv_file = pandas.read_csv(csv_file_path)
    csv_file = csv_file.dropna(how='all')
    csv_file.columns = [col.strip().rstrip(',') for col in csv_file.columns]
    
    csv_file = csv_file.iloc[:,:-1]
    
    fig, ax = plt.subplots(figsize=(70, 70))
    ax.axis('off')
    
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', 
              '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9',
              '#F8C471', '#82E0AA', '#F1948A', '#85C1E9', '#D7BDE2',
              '#F9E79F', '#ABEBC6', '#AED6F1', '#FAD7A0', '#E8DAEF']
    
    table = plt.table(
        cellText=csv_file.values,
        colLabels=csv_file.columns,
        cellLoc='center',
        loc='center',
        colColours=colors
    )

    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 2)

    for i in range(len(csv_file.columns)):
        table[(0, i)].set_text_props(weight='bold')
    
    plt.title('CPU Performance Data', fontsize=32, pad=20)
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    
    print(f"Table saved as: {output_file}")


def create_heatmaps(csv_file_path, output_dir, fixed_n=4096):
    df = pandas.read_csv(csv_file_path)
    df.columns = [col.strip().rstrip(',') for col in df.columns]
    
    
    df_filtered = df[df['sample time'].str.contains(f'-{fixed_n}', na=False)]
    
    metrics = ['cycles', 'IPC', 'miss percentage']
    
    for metric in metrics:
        plt.figure(figsize=(10, 8))
        
        
        data = []
        algorithms = ['bubble', 'insertion', 'merge']
        layouts = ['array', 'list']
        
        for alg in algorithms:
            row = []
            for layout in layouts:
                config_mask = df_filtered['sample time'].str.contains(f'{layout}-.*-{alg}-{fixed_n}')
                if config_mask.any():
                    value = df_filtered[config_mask][metric].values[0]
                    if isinstance(value, str):
                        value = value.replace("'", "").replace('GHz', '').replace('%', '')
                    row.append(float(value))
                else:
                    row.append(0)
            data.append(row)

        data_array = pandas.DataFrame(data, index=algorithms, columns=layouts)
        sns.heatmap(data_array, annot=True, fmt='.2f', cmap='YlOrRd', 
                   cbar_kws={'label': metric})
        plt.title(f'{metric} at N={fixed_n}')
        plt.tight_layout()
        
        safe_name = metric.replace(' ', '_')
        plt.savefig(f"{output_dir}/heatmap_{safe_name}_N{fixed_n}.png", dpi=300, bbox_inches='tight')
        plt.close()



if __name__ == '__main__':
    create_heatmaps('2025-10-24-18:14:12.517334/average.csv', '2025-10-24-18:14:12.517334' + '/plots')