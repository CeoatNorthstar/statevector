import numpy as np



# ---------------------------------------------------------------------------
# BLOCK 1: Gate matrices
# ---------------------------------------------------------------------------
# A single-qubit gate is a 2x2 matrix. A qubit's state is a 2-entry complex
# vector: |0> = [1, 0], |1> = [0, 1]. Applying a gate = matrix * vector.
#
# H (Hadamard): puts a qubit into equal superposition. H|0> = (|0>+|1>)/sqrt2.
# X (NOT):      flips |0> <-> |1>.
# CNOT is a 2-qubit gate, so it's not here — we handle it specially in BLOCK 4.


INV_SQRT2 = 1 / np.sqrt(2)

H = np.array([[INV_SQRT2, INV_SQRT2], 
             [INV_SQRT2, -INV_SQRT2]], dtype=complex)


X = np.array([[0, 1], 
              [1, 0]], dtype=complex)


Z = np.array([[1, 0], 
              [0, -1]], dtype=complex)


Y = np.array([[0, -1j], 
              [1j, 0]], dtype=complex)

""""

BLOCK 2: Build the initial state vector
"""


def init_state(num_qubits):
    state = np.zeros(2**num_qubits, dtype=complex)
    state[0] = 1
    return state

# ---------------------------------------------------------------------------
# BLOCK 3: Apply a single-qubit gate  
# ---------------------------------------------------------------------------
# Problem: the gate is a tiny 2x2 matrix, but the state is a giant 2^N vector.
# How does a 2x2 act on a 2^N vector? Conceptually it's a tensor product —
# the gate acts on ONE qubit and "identity" acts on all the others. Building
# the full 2^N x 2^N matrix would work but wastes huge memory. The clever
# trick below avoids that entirely.
#
# Key idea: every basis-state index (0 .. 2^N - 1) is just a binary number,
# and bit number `target` of that index tells you whether THIS qubit is 0 or 1
# in that basis state. So the 2^N amplitudes split into PAIRS: each pair is two
# indices that are identical except for the target bit (one has it 0, one has
# it 1). The 2x2 gate acts on exactly those pairs, independently.
#
# Example, N=2, target qubit = 0 (the rightmost bit):
#   index 00 (0) and 01 (1) form a pair  (differ in bit 0)
#   index 10 (2) and 11 (3) form a pair  (differ in bit 0)
# For each pair we grab [amp_where_bit_is_0, amp_where_bit_is_1], multiply by
# the 2x2 gate, and write the two results back.
#
# We find each pair using bit math:
#   - a "stride" of 2^target separates the 0-partner from the 1-partner
#   - we loop over all indices where the target bit is 0, and pair each with
#     index + stride (which has the target bit flipped to 1).


def apply_single(state, gate, target, num_qubits):
    stride = 1 << target
    new_state = state.copy()
    

    for i in range(2** num_qubits):

        if i & stride == 0:
            j = i | stride
            a = state[i]
            b = state[j]
            new_state[i] = a * gate[0, 0] + b * gate[0, 1]
            new_state[j] = a * gate[1, 0] + b * gate[1, 1]
            
    return new_state

# Apply a cnot gate



def apply_cnot(state, target, control, num_qubits):
    control_stride = 1 << control
    target_stride = 1 << target
    new_state = state.copy()


    for i in range(2** num_qubits):
        control_is_on = (i & control_stride) != 0
        target_is_zero = (i & target_stride) == 0

        if control_is_on and target_is_zero:
            j = i ^ target_stride
            new_state[i], new_state[j] = new_state[j], new_state[i]

    return new_state

# Measure a qubit


def measure(state, num_qubits, shots=1024):
    probabilities = np.abs(state)**2
    probabilities /= np.sum(probabilities)

    outcomes = np.random.choice(len(state), size=shots, p=probabilities)

    counts={}


    for index in outcomes:

        bitstring = format(index, '0{}b'.format(num_qubits))
        counts[bitstring] = counts.get(bitstring, 0) + 1

    return counts

# Test - Build a bell state and check it



if __name__ == "__main__":
    n = 2
    state = init_state(n)

    state = apply_single(state, H, target=0, num_qubits=n)

    print("Statevector (amplitudes) After applying H:")
    for i, amp in enumerate(state):
        label = format(i, '0{}b'.format(n))

        print(" |{}> {:+.3f}{:-.3f}".format(label, amp.real, amp.imag))

    state = apply_single(state, Z, target=0, num_qubits=n)
    # after applying Z
    print("Statevector (amplitudes) After applying Z:")
    for i, amp in enumerate(state):
        label = format(i, '0{}b'.format(n))

        print(" |{}> {:+.3f}{:-.3f}".format(label, amp.real, amp.imag))

    state = apply_cnot(state, control=0, target=1, num_qubits=n)


    print("Statevector (amplitudes) After applying CNOT:")
    for i, amp in enumerate(state):
        label = format(i, '0{}b'.format(n))

        print(" |{}> {:+.3f}{:-.3f}".format(label, amp.real, amp.imag))


    print("\nMeasurement counts (1024 shots):")
    counts = measure(state, n, shots=1024)

    for bitstring in sorted(counts):
        print(" {}: {}".format(bitstring, counts[bitstring]))
   
