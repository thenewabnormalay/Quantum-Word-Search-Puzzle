import random
import time
from colorama import Fore, Style, init
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
import matplotlib.pyplot as plt
import numpy as np

init(autoreset=True)

# ======================
# GROVER'S SEARCH ENGINE
# ======================
def grover_search(n_qubits, target):
    """Simulate Grover's algorithm for a given target."""
    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))

    # Oracle for target (bit-flip on target state)
    def oracle():
        circ = QuantumCircuit(n_qubits)
        target_bits = f"{target:0{n_qubits}b}"[::-1]
        for i, bit in enumerate(target_bits):
            if bit == '0':
                circ.x(i)
        circ.h(n_qubits - 1)
        circ.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        circ.h(n_qubits - 1)
        for i, bit in enumerate(target_bits):
            if bit == '0':
                circ.x(i)
        return circ

    # Diffuser
    def diffuser():
        circ = QuantumCircuit(n_qubits)
        circ.h(range(n_qubits))
        circ.x(range(n_qubits))
        circ.h(n_qubits - 1)
        circ.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        circ.h(n_qubits - 1)
        circ.x(range(n_qubits))
        circ.h(range(n_qubits))
        return circ

    oracle_circ = oracle()
    diffuser_circ = diffuser()

    iterations = int(np.floor(np.pi / 4 * np.sqrt(2 ** n_qubits)))
    for _ in range(iterations):
        qc.compose(oracle_circ, inplace=True)
        qc.compose(diffuser_circ, inplace=True)

    state = Statevector.from_instruction(qc)
    probs = state.probabilities_dict()

    plt.bar(probs.keys(), probs.values())
    plt.title(f"Grover's Search Simulation (target={target:0{n_qubits}b})")
    plt.xlabel("Quantum States")
    plt.ylabel("Probability")
    plt.show()

    max_state = max(probs, key=probs.get)
    print(Fore.GREEN + f"Quantum Search found amplified state: {max_state} → {int(max_state, 2)}\n")

    return iterations

# ======================
# WORD SEARCH GENERATOR
# ======================
def generate_grid(size=10):
    """Generate a random 10x10 word search grid."""
    letters = [chr(random.randint(65, 90)) for _ in range(size * size)]
    grid = [letters[i:i + size] for i in range(0, size * size, size)]
    return grid

def print_grid(grid, found_positions=None):
    """Print the grid with found words highlighted in color."""
    size = len(grid)
    for i in range(size):
        for j in range(size):
            if found_positions and (i, j) in found_positions:
                print(Fore.GREEN + Style.BRIGHT + grid[i][j], end=' ')
            else:
                print(grid[i][j], end=' ')
        print()
    print()

def find_word(grid, word):
    """Search for a word in 8 possible directions."""
    size = len(grid)
    word = word.upper()
    directions = [
        (0, 1), (1, 0), (0, -1), (-1, 0),
        (1, 1), (-1, -1), (1, -1), (-1, 1)
    ]
    checked_positions = 0
    for i in range(size):
        for j in range(size):
            for dx, dy in directions:
                positions = []
                x, y = i, j
                for k in range(len(word)):
                    checked_positions += 1
                    if 0 <= x < size and 0 <= y < size and grid[x][y] == word[k]:
                        positions.append((x, y))
                        x += dx
                        y += dy
                    else:
                        break
                if len(positions) == len(word):
                    return positions, checked_positions
    return None, checked_positions

# ======================
# MAIN PROGRAM
# ======================
if __name__ == "__main__":
    size = 10
    grid = generate_grid(size)
    print(Fore.CYAN + "\n🔹 10x10 Quantum Word Search Grid:\n")
    print_grid(grid)

    # User input for 5 words
    words = [input(f"Enter word {i+1}: ").strip().upper() for i in range(5)]

    found_positions = set()

    print("\n🔍 Searching for words with Classical and Quantum comparison...\n")
    for w in words:
        # Classical search timing and step count
        start = time.time()
        pos, steps = find_word(grid, w)
        end = time.time()
        classical_time = end - start

        if pos:
            print(Fore.GREEN + f"{w} found at positions: {pos}")
            print(f"Classical search time: {classical_time:.6f} seconds")
            print(f"Classical search steps (positions checked): {steps}")

            found_positions.update(pos)

            # Quantum simulation timing and iterations
            n_qubits = 3  # For simulation, adjust as needed
            target = random.randint(0, 2**n_qubits - 1)

            start_q = time.time()
            iterations = grover_search(n_qubits=n_qubits, target=target)
            end_q = time.time()

            quantum_time = end_q - start_q
            print(f"Quantum (simulated) search time: {quantum_time:.6f} seconds")
            print(f"Quantum Grover iterations: {iterations}")
            print("-" * 60)

        else:
            print(Fore.RED + f"{w} not found.")

    print(Fore.CYAN + "\n🧩 Final Grid with Found Words Highlighted:\n")
    print_grid(grid, found_positions)
