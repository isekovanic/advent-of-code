import sys

sys.path.append('../../')

from Core import SolverCore

class Solver(SolverCore):
    def _solve(self, problem_input):
        result = 0
        for line in problem_input:
            line = line.strip()
            for k in range(1, len(line) + 1):
                known = ['?'] * k
                length_possible = True
                for i in range(0, len(line), k):
                    slice = line[i:i + k]
                    if len(slice) < k:
                        slice = slice + '?' * (k - len(slice))
                    for j in range(len(slice)):
                        if slice[j] != '?':
                            if known[j] != '?' and known[j] != slice[j]:
                                length_possible = False
                                break
                            else:
                                known[j] = slice[j]
                    
                    if not length_possible:
                        break
                
                if length_possible:
                    result += k
                    break

        return result


solver = Solver(16, { 'test': 'input_test_p1.txt' })
solver.solve()