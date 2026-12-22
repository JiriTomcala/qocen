
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QAOAAnsatz
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.converters import QuadraticProgramToQubo
from qiskit.quantum_info import SparsePauliOp
from qiskit_aer import AerSimulator


def run(SHOTS:int, N_P:int, N_M:int, P:list[float], M:list[float]):

    if (len(P)) != N_P:
        print("Sources?")
        return
    
    if (len(M)) != N_M:
        print("Consumers?")
        return
    
    print("SHOTS = ", SHOTS)
    print("Sources = ", P)
    print("Consumers = ", M)

    N = N_P * N_M

    global global_evals, global_min_cost, global_min_cost_old, global_min_bitstring, global_min_bitstring_old
    global_evals = 0
    global_min_cost = np.inf
    global_min_cost_old = global_min_cost
    global_min_bitstring = '0'*N
    global_min_bitstring_old = global_min_bitstring
    
    how_many_same_min_cost_in_row = 0
    
    eps = 0.5
    MAX_SAME_MIN_COST_IN_ROW = int(1.5 * N / np.log2(SHOTS))
    
    x = []
    for i in range(N):
        x.append(f'x{i}')
    
    qubo_const_coeff = sum(np.square(P))
    
    qubo_linear_coeffs = []
    for i in range(N_P):
        for j in range(N_M):
            qubo_linear_coeffs.append(M[j]*(M[j]-2*P[i]))
    
    qubo_quadratic_coeffs = {}
    for i in range(N_P):
        for j in range(N_M):
            for k in range(j+1,N_M):
                qubo_quadratic_coeffs[(x[j+i*N_M], x[k+i*N_M])] = 2 * M[j] * M[k]
    
    qubo = QuadraticProgram()
    for i in range(N):
        qubo.binary_var(x[i])
    
    qubo.minimize(constant = qubo_const_coeff,
                  linear = qubo_linear_coeffs,
                  quadratic = qubo_quadratic_coeffs)

    for i in range(N_M):
        linear_constraint = {}
        for j in range(N_P):
            linear_constraint[x[i+j*N_M]] = 1
        qubo.linear_constraint(linear = linear_constraint, sense="L", rhs=1.0)

    qcbo = qubo
    converter = QuadraticProgramToQubo()
    qubo = converter.convert(qcbo)
    cost_hamiltonian, offset = qubo.to_ising()

    
    def cost_function(bit_string):
        global global_min_cost
        global global_min_bitstring
        bit_list = []
        for ch in bit_string[::-1]:
            bit_list.append(int(ch))
        cost = qubo.objective.evaluate(bit_list)
        if cost <= global_min_cost and bit_string != global_min_bitstring_old:
            global_min_cost = cost
            global_min_bitstring = bit_string
        return cost

    
    def compute_expectation_value(counts):
        avg = 0
        sum_count = 0
        for bitstring, count in counts.items():
            obj = cost_function(bitstring)
            avg += obj * count
            sum_count += count
        return avg / sum_count

    
    def cost_func_estimator(params, ansatz):
        global global_evals
        global_evals += SHOTS
        job = simulator.run(ansatz.assign_parameters([params[0]]), shots=SHOTS)
        result = job.result()
        counts = result.get_counts()
        cost = compute_expectation_value(counts)
        return cost

    
    simulator = AerSimulator()

    # WS-RPS-QAOA
    print()
    print("Shots\t Energy \t Minimum \t Solution")
    print("---------------------------------------------------------")
    
    while global_min_cost != 0:
        
        params = np.random.rand(2) * 2 * np.pi
    
        if global_min_cost == global_min_cost_old:
            how_many_same_min_cost_in_row += 1
        else:
            eps = 0.05
            how_many_same_min_cost_in_row = 0
      
        if how_many_same_min_cost_in_row >= MAX_SAME_MIN_COST_IN_ROW-1:
            eps = 0.5
            global_min_cost = np.inf
    
        global_min_cost_old = global_min_cost
        
        qc_init = QuantumCircuit(N)
        for i in range(N):
            if global_min_bitstring[N-1-i] == '0':
                qc_init.ry(2*np.arcsin(np.sqrt(eps)),i)
            if global_min_bitstring[N-1-i] == '1':
                qc_init.ry(2*np.arcsin(np.sqrt(1-eps)),i)
    
        qc_mixer = QuantumCircuit(N)
        for i in range(N):
            if global_min_bitstring[N-1-i] == '0':
                qc_mixer.ry(-2*np.arcsin(np.sqrt(eps)),i)
            if global_min_bitstring[N-1-i] == '1':
                qc_mixer.ry(-2*np.arcsin(np.sqrt(1-eps)),i)
            qc_mixer.rz(-2*params[1],i)
            if global_min_bitstring[N-1-i] == '0':
                qc_mixer.ry(2*np.arcsin(np.sqrt(eps)),i)
            if global_min_bitstring[N-1-i] == '1':
                qc_mixer.ry(2*np.arcsin(np.sqrt(1-eps)),i)
    
        circuit = QAOAAnsatz(cost_operator=cost_hamiltonian, reps=1, initial_state=qc_init, mixer_operator=qc_mixer)
        circuit.measure_all()
    
        global_min_bitstring_old = global_min_bitstring
    
        cost = cost_func_estimator(params, circuit.decompose().decompose())
    
        print(global_evals, "\t", cost, "\t", global_min_cost, "\t", global_min_bitstring)
    
    print("OPTIMIZED !!!")
    print()

    return global_min_bitstring



