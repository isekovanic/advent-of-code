import sys
from collections import deque

sys.path.append('../../')
# lolz :3
sys.setrecursionlimit(25000)

from Core import SolverCore

# Ok so let me preface this with the fact that I am not the proudest with this piece of code. I know
# it's a hot mess and I'm sure there is some clever way to do this, but I can't figure it out. So
# instead we have frankestein over here.
#
# p2 builds directly on p1's propagation engine, because local neighbor rules alone get us
# most of the way there before hitting ambiguous pockets where every remaining damaged tile still
# has at least 2 locally valid pipe shapes. Technically, the pure dfs would work on its own too
# but this greatly speeds it up as it cleans the grid up significantly before we even begin the
# backtracking algorithm.
#
# The missing piece is the global constraint, so that every non wall tile on the board has to form one
# single closed loop. Locally, a corner like `7` or `L` might fit its immediate neighbors just fine,
# yet prevent a tiny isolated mini loop from connecting to the rest of the circuit.
#
# To enforce this directly on the grid whenever testing a candidate pipe, we take advantage of the
# fact that every pipe connects two neighbors. Starting from one connected neighbor, we walk step by step
# along the existing pipes until we either hit an unsolved `.` (safe, still an open wire) or arrive at
# the other neighbor. If we reach the other side and the path length is smaller than the total number
# of non wall tiles on the board, that shape closes a premature loop and gets rejected immediately.
#
# From there, the solver becomes a back and forth between constraint propagation and DFS
# backtracking:
# 1. First, run the p1 queue pass to wipe out all the low hanging fruits
# 2. Scan the remaining `.` tiles and pick the one with the fewest legal candidates (MRV heuristic)
#    to keep branching minimal and immediately backtrack if any tile drops to 0 candidates
# 3. Try each valid candidate, trigger another propagation wave to cascade its consequences and
#    recurse.
#
# The only semi clever trick used here is instead of copying a 140 x 140 (my input at least) grid
# at every step, we record each modified cell on an undo log and roll the mutations back in reverse
# whenever a branch hits a dead end.


print_times = {
    '|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13,
}

pipe_dirs = {
    '|': {(-1, 0), (1, 0)},
    '-': {(0, -1), (0, 1)},
    'F': {(1, 0), (0, 1)},
    '7': {(1, 0), (0, -1)},
    'L': {(-1, 0), (0, 1)},
    'J': {(-1, 0), (0, -1)},
}

dirs = {(-1, 0), (1, 0), (0, -1), (0, 1)}


class Solver(SolverCore):
    def can_put(self, grid, m, n, x, y):
        return 0 <= x < m and 0 <= y < n and grid[x][y] != '#'

    def closes_premature_loop(self, grid, total_pipes, x, y, ch):
        # ch connects (x, y) to two neighbors, n1 and n2
        (dx1, dy1), (dx2, dy2) = pipe_dirs[ch]
        curr = (x + dx1, y + dy1)
        target = (x + dx2, y + dy2)
        prev = (x, y)
        steps = 0

        # walk along existing pipes from n1 until hitting '.' or target
        while grid[curr[0]][curr[1]] in pipe_dirs:
            steps += 1
            if curr == target:
                # reached n2, valid only if this loop includes EVERY pipe tile
                return (steps + 1) < total_pipes

            # find the next connected neighbor that isn't `prev`
            cx, cy = curr
            moved = False
            for ddx, ddy in pipe_dirs[grid[cx][cy]]:
                nxt = (cx + ddx, cy + ddy)
                if nxt != prev:
                    prev, curr = curr, nxt
                    moved = True
                    break
            if not moved:
                break

        return False

    def get_candidates(self, grid, total_pipes, x, y):
        m, n = len(grid), len(grid[0])
        must_connect = set()
        blocked = set()

        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            opp = (-dx, -dy)
            if not self.can_put(grid, m, n, nx, ny):
                blocked.add((dx, dy))
            elif grid[nx][ny] in pipe_dirs:
                if opp in pipe_dirs[grid[nx][ny]]:
                    must_connect.add((dx, dy))
                else:
                    blocked.add((dx, dy))

        # keep only pipe shapes that match all local neighbor constraints without closing an isolated miniloop
        valid = []
        for ch, p_dirs in pipe_dirs.items():
            # ensure the pipe connects to all incoming neighbors and avoids all walls/blocked sides
            if must_connect.issubset(p_dirs) and blocked.isdisjoint(p_dirs):
                if not self.closes_premature_loop(grid, total_pipes, x, y, ch):
                    valid.append(ch)
        return valid

    def propagate(self, grid, total_pipes, seeds, changes):
        m, n = len(grid), len(grid[0])
        queue = deque(seeds)

        while queue:
            cx, cy = queue.popleft()
            if grid[cx][cy] != '.':
                continue

            candidates = self.get_candidates(grid, total_pipes, cx, cy)
            if len(candidates) == 0:
                # contradiction !
                return False
            if len(candidates) == 1:
                changes.append((cx, cy, grid[cx][cy]))
                grid[cx][cy] = candidates[0]
                for dx, dy in dirs:
                    nx, ny = cx + dx, cy + dy
                    if self.can_put(grid, m, n, nx, ny) and grid[nx][ny] == '.':
                        queue.append((nx, ny))
        return True

    def dfs(self, grid, total_pipes):
        m, n = len(grid), len(grid[0])
        min_candidate = None

        # mrv logic
        for i in range(m):
            for j in range(n):
                if grid[i][j] != '.':
                    continue
                
                candidates = self.get_candidates(grid, total_pipes, i, j)
                nb_candidates = len(candidates)
                
                if nb_candidates == 0:
                    # dead end, impossible state
                    return False
                
                if min_candidate is None or nb_candidates < min_candidate[0]:
                    min_candidate = (nb_candidates, candidates, (i, j))
        
        if min_candidate is None:
            # no ',' characters remain, so this is solved
            return True
            
        _, best_cands, best_cell = min_candidate
        x, y = best_cell
        
        for ch in best_cands:
            changes = [(x, y, '.')]
            grid[x][y] = ch
            neighbors = [
                (x + dx, y + dy) for dx, dy in dirs
                if self.can_put(grid, m, n, x + dx, y + dy) and grid[x + dx][y + dy] == '.'
            ]
            if self.propagate(grid, total_pipes, neighbors, changes) and self.dfs(grid, total_pipes):
                return True

            # undo all mutations made during this guess as it led to adead end
            for rx, ry, old_val in reversed(changes):
                grid[rx][ry] = old_val

        return False

    def _solve(self, problem_input):
        grid = [list(line.strip()) for line in problem_input]
        m, n = len(grid), len(grid[0])
        total_pipes = sum(row[j] != '#' for row in grid for j in range(n))

        all_dots = [(i, j) for i in range(m) for j in range(n) if grid[i][j] == '.']
        # get rid of the low hanging fruits first
        self.propagate(grid, total_pipes, all_dots, [])
        # run the actual propagation
        self.dfs(grid, total_pipes)

        result = 0
        for i in range(m):
            for j in range(n):
                result += print_times.get(grid[i][j], 0) * (1 + i + 1000 * j)

        return result

solver = Solver(2663193)
solver.solve()