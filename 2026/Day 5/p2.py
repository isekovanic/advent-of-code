import sys

sys.path.append('../../')

from Core import SolverCore

class Solver(SolverCore):
    def get_result(self, state, button):
        raw = button[1:-1]
        new_state = state
        
        if raw == 'oct':
            new_state = int(format(format(new_state, 'o')))
        elif raw == 'bksp':
            new_state //= 10
        else:
            if len(raw) == 1:
                new_state = int(str(new_state) + raw)
            elif raw[0] == '*':
                new_state *= int(raw[1:])
            elif raw[0] == '/':
                new_state //= int(raw[1:])
            else:
                f, t = raw.split('->')
                new_state = int(str(new_state).replace(f, t))
        
        if len(str(new_state)) <= 4:
            return new_state
                
        return state
    def _solve(self, problem_input):
        buttons = problem_input[0].strip().split(' ')

        visited = {0}
        queue = [0]

        while queue:
            current = queue.pop(0)
            for button in buttons:
                nxt = self.get_result(current, button)
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)

        return sum(visited)


solver = Solver(35332647)
solver.solve()