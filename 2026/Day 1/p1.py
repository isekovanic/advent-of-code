import sys

sys.path.append('../../')

from Core import SolverCore

import math
from collections import defaultdict

class Solver(SolverCore):
    def _solve(self, problem_input):
        ids = defaultdict(int)
        
        for id in problem_input:
             ids[id.strip()] += 1
        
        return math.prod([int(y[0]) for y in sorted(ids.items(), key=lambda x: -x[1])[:3]])


solver = Solver(186276)
solver.solve()