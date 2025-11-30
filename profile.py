import file_handling
import datetime
import os
import csv_handling
import sys



REPEAT = 4

TIMESTAMP = str(datetime.datetime.now()).replace(' ', '-')



def compute_average(previous, new, n):
    if n == 1:
        return new
    
    result = [previous[0]]
    for i in range(1, len(previous) - 1):
        if i == 2:
            adding = float(new[i][:-3])
            if adding == 0:
                # eliminate invalid data
                adding = float(previous[i][:-3])

            item = float(previous[i][:-3]) * (n - 1) + adding
            item /= n
            item = str(item) + 'GHz'

        elif i == 7 or i == 10:
            adding = float(new[i][:-1])
            if adding == 0:
                # eliminate invalid data
                adding = float(previous[i][:-1])
            
            item = float(previous[i][:-1]) * (n - 1) + adding
            item /= n
            item = str(item) + '%'

        elif i == 4 or i >= 17:
            adding = float(new[i])
            if adding == 0:
                # eliminate invalid data
                adding = float(previous[i])

            item = float(previous[i]) * (n - 1) + adding
            item /= n

        else:
            adding = float(new[i].replace("'", ''))
            if adding == 0:
                # eliminate invalid data
                adding = float(previous[i].replace("'", ''))

            item = float(previous[i].replace("'", '')) * (n - 1) + float(new[i].replace("'", ''))
            item /= n
        
        result.append(str(item))

    return result



def perform(code_file, parameters, path, id):
    parameters_string = ''
    for word in parameters:
        parameters_string += str(word) + ' '

    average = list()
    for x in range(REPEAT):
        os.system(f'gcc -g -O0 -o bin_file {code_file}')
        os.system(f'sudo perf stat -o {path}/raw-analysis.txt -e cycles,instructions,cache-references,cache-misses,branch-instructions,branch-misses,task-clock,faults,context-switches,LLC-load-misses,LLC-store-misses,dTLB-load-misses,dTLB-store-misses -B -- ./bin_file {parameters_string}')
        if x != 0:  # skip cold start
            with open(path + '/raw-analysis.txt') as file:
                cpu, io, data = csv_handling.add_csv_row(file, path + '/analysis.csv', id)
                average = compute_average(average, data, x)

    csv_handling.add_csv_average_row(average, path + '/average.csv')
    
    print(f'gcc -pg -g -O0 -o bin_file {code_file}')
    print(f'./bin_file {parameters_string}')
    print(f'sudo gprof -bq bin_file gmon.out > {path}/raw-analysis.txt')
    os.system(f'gcc -pg -g -O0 -o bin_file {code_file}')
    os.system(f'./bin_file {parameters_string}')
    os.system(f'sudo chmod 777 {path}/raw-analysis.txt')
    os.system(f'sudo gprof -bq bin_file gmon.out > {path}/raw-analysis.txt')

    file_handling.create_call_graph(path + '/raw-analysis.txt', path + '/call-graphs', id)


code_file = ''
try:
    code_file = sys.argv[1]
except:
    raise Exception("Usage: profile.py code.c <parameters>")

os.makedirs(TIMESTAMP, exist_ok=True)


path = TIMESTAMP
os.makedirs(path, exist_ok=True)
os.makedirs(path + '/call-graphs', exist_ok=True)
csv_file = path + '/average.csv'
csv_handling.csv_initialize(path + '/analysis.csv')
csv_handling.csv_initialize(csv_file)


parameters = sys.argv[2:]

# You can call perform in a loop
id = 'parameter set #1'
perform(code_file, parameters, path, id)

plot_csv = path + '/analysis.csv' # or ccsv_file if you want
csv_handling.draw_graph(plot_csv, path + '/plots')
csv_handling.draw_table(plot_csv, path + '/plots', 'table')



