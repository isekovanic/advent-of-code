import sys

sys.path.append('../../')

from Core import SolverCore

# haha python :3
class Solver(SolverCore):
    def _solve(self, problem_input):
        namespace = { 'acc': 2026 }
        
        for line in problem_input:
            line = line.strip()
            
            if 'if' in line:
                line += ' else acc'
            
            exec(line, namespace)

        return namespace['acc']


solver = Solver(3545)
solver.solve()