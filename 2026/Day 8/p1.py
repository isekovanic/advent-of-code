import sys

sys.path.append('../../')

from Core import SolverCore

class Solver(SolverCore):
    def _solve(self, problem_input):
        seed, start, length = [x.strip().split(': ')[1] for x in problem_input]
        start = int(start)
        length = int(length)
        
        idx = 0
        step = 1
        while len(seed) < start + length + 1:
            adder = seed[idx:idx + step][::-1]
            
            idx += 1
            step += 1
            seed += adder

        return seed[start - 1:start + length - 1]


solver = Solver('dceacbed')
solver.solve()