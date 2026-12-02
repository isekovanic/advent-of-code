import sys

sys.path.append('../../')

from Core import SolverCore

rules = 'roygbv' * 2

class Solver(SolverCore):
    def _solve(self, problem_input):
        current = 'r'
        result = 0
        
        original = problem_input[0]
        rearranged = original.count('r') * 'r' + ''.join([original.count(rule) * rule for rule in 'roygbv'[1:][::-1]])
        
        for pos in rearranged:
            current_idx = rules.index(current)
            next_idx = rules.index(pos, current_idx + 1)
            
            result += next_idx - current_idx
            
            current = rules[next_idx]

        return result


solver = Solver(32, { 'test': 'input_test_p2.txt' })
solver.solve()