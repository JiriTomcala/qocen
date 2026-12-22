# Manual - qocen software package

## Description
Quantum Optimization of Community Energy Network (QOCEN) is software that performs quantum optimization of the internal connectivity of a community energy network using WS-RPS-QAOA. The number of shots per iteration, as well as the network's sources and consumers, can be specified as input parameters for the 'run' function. The program outputs an optimized instantaneous internal connectivity structure, which enables the highest possible degree of independence from the public distribution grid.

## Installation
Installation can be done in the standard way using *pip* from the qocen folder. Before doing so, however, it is advisable to create a separate environment for these purposes using *venv* or *conda*.

```bash
python -m venv .venv && source .venv/bin/activate     # Python >= 3.10
cd qocen
pip install .

```

## Usage from Python
Usage is very simple and intuitive in Python. Just import the *run* function and use it as shown in the example below. The run should find one of the truly optimal solutions (global minimums) to this particular optimization problem after several iterations. 

```python
from qocen import run
print(run(100, 2, 10, [8, 12], [7, 2, 3, 3, 5, 2, 2, 3, 5, 5]))
```
It is possible that it will find a different optimal solution when it is run again. When reducing the number of shots, for example to 10, the number of iterations will increase, but it is possible that it will then find the optimal solution for a smaller total number of shots.

## Documentation
The function that performs the quantum optimization itself is *run*, which is defined as follows:

```python
run(SHOTS:int, N_P:int, N_M:int, P:list[float], M:list[float])
```
PARAMETERS:
<ul>
    <li>SHOTS - number of shots in one iteration</li>
    <li>N_P - number of sources</li>
    <li>N_M - number of consumers</li>
    <li>P - list of sources' instant powers (same units as M)</li>
    <li>M - list of consumers' instant consumptions (same units as P)</li>
</ul>

RETURN TYPE: \
  string 

RETURN: \
  An optimized instantaneous internal connectivity structure 

The *run* function uses  a noise-free simulator for executing a quantum circuit, so a quantum computer is not required in this version. 

### Acknowledgment
This software has been supported by EU funds under the project "Increasing the resilience of power grids in the context of decarbonisation, decentralisation and sustainable socioeconomic development", CZ.02.01.01/00/23\_021/0008759, through the Operational Programme Johannes Amos Comenius.


### Licence
Copyright 2026 Jiri Tomcala \
Licensed under CC-BY-4.0: https://creativecommons.org/licenses/by/4.0/ \
Full legal code: https://creativecommons.org \
Attribution required; no warranties. 
