# Profiling Visualizer

### Description
This Python script aims to simplify the profiling of C programs using the `perf` and `gprof` tools, as it's more convenient to compare runs based on a metric on a graph rather than looking for a specific metric in several `perf` results and comparing numbers. Moreover, the`gprof` call graph is sometimes missing some functions and is, therefore, incomplete. This script interprets `gprof` profiling data and synthesizes a thorough call graph.

### Features
- metric graphs for `cycles`, `instructions`,`cache-references`, `cache-misses`, `branch-instructions`, `branch-misses`, `task-clock`, `faults`, `context-switches`, `LLC-load-misses`, `LLC-store-misses`, `dTLB-load-misses`, `dTLB-store-misses` (using `perf`)
- call graph (using `gprof`)
- `csv` file gathering all performance metrics of every time the C code is executed
- `csv` file gathering average data of each performance metric, one row per parameter set

### Usage

```
python3 profile.py code.c [C-code-parameters]
```

You can try profiling `sample_merge_sort.c`. There are two directories in `.\sample` that are the result of profiling the same sample code.

### Examples
![branch miss graph](./sample/example-pictures/branch_misses.png)

![call graph](./sample/example-pictures/32768-merge-sort.png)

### Adaptability
In order to profile your code with different parameters, you should modify ` profile.py` so that it loops through different parameters.

``` python
# ...
for par1 in LIST1:
    for par2 in LIST2:
        for par3 in LIST3:
            parameters = [par1, par2, par3]
            id = f'X={par1} Y={par2} Z={par3}'
            perform(code_file, parameters, path, id)
# ...
```
> Assuming the provided C code takes 3 parameters as input.

Additionally, if your C program needs to be compiled using special flags (for example, it needs to include some other C files), you can simply modify `profile.py` to compile your C code accordingly.