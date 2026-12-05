import sys

sys.path.append('../../')

from Core import SolverCore
import itertools

class Solver(SolverCore):
    def get_result(self, buttons):
        result = 0
        for button in buttons:
            raw = button[1:-1]
            
            if raw == 'oct':
                result = int(format(format(result, 'o')))
            elif raw == 'bksp':
                result //= 10
            else:
                if len(raw) == 1:
                    result = int(str(result) + raw)
                elif raw[0] == '*':
                    result *= int(raw[1:])
                elif raw[0] == '/':
                    result //= int(raw[1:])
                else:
                    f, t = raw.split('->')
                    result = int(str(result).replace(f, t))
        
        return result
    def _solve(self, problem_input):
        result = set([])
        buttons = problem_input[0].strip().split(' ')
        
        for combination in itertools.product(buttons, repeat=3):
            result.add(self.get_result(combination))

        return sum(result)


solver = Solver(4268)
solver.solve()