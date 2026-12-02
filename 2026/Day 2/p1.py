import sys

sys.path.append('../../')

from Core import SolverCore

rules = 'roygbv' * 2

class Solver(SolverCore):
    def _solve(self, problem_input):
        current = 'r'
        result = 0
        
        for pos in problem_input[0].strip():
            current_idx = rules.index(current)
            next_idx = rules.index(pos, current_idx + 1)
            
            result += next_idx - current_idx
            
            current = rules[next_idx]

        return result


solver = Solver(16, { 'test': 'input_test_p1.txt' })
solver.solve()