import sys

sys.path.append('../../')

from Core import SolverCore

# So at first glance, this looks like a pretty straightforward elimination puzzle. But once you get
# into the nitty gritty details it becomes a bit more complicated to cover all edge cases (at least
# was for me).
# If we think about it a bit more, we can see that any damaged `.` tile snaps into place the moment
# we know either 2 directions it MUST connect to or 2 directions it CANNOT connect to. This reformulates
# the problem into either finding corners (no other option than one of the cornering tiles) or some place
# where we know only one direction would fit (otherwise the whole grid becomes invalid).
#
# Let's first cover corners as they are easier. Here, we let the walls the direction inwards from their sides.
# A single `#` next to a `.` (like `#.`) is ambiguous (`|`, `L`, or `F` all fit), whereas a corner has two
# blockers right out of the gate and locks in immediately. Either pointing into its neighbor to force
# the path along the wall or pointing away and turning that neighbor into a new corner.
#
# The catch with only seeding the outer corners is that the border wave can stall out before ever
# reaching the middle. Even in the first example (`F..JF.` / `L..7..`), that `J` in the middle gets
# solved purely from the preexisting pipes around it while surrounded by unsolved `.`'s. Undamaged
# pipes can be seen as fixed anchors, so neighbors pointing into `.` force a connection, while neighbors
# pointing away (like a `-` right above a `.`) act just like `#` walls, creating "soft" corners anywhere on
# the board.
#
# So instead of treating corners, walls and interior pockets as separate phases, one rule covers
# all of them. Every pipe maps to its 2 connection directions with a reverse lookup back to the
# character so we don't drown in if/else checks. Any damaged tile with 2 known connections or 2 dead
# ends immediately resolves to its exact shape.
#
# From there, we scan the grid once to seed a queue with everything already forced at the start,
# update the board in place as each solved tile cascades new constraints to its neighbors (skipping
# anything already filled in along the way) and sum the print times across the final grid.



print_times = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

pipe_dirs = {
    '|': {(-1, 0), (1, 0)},
    '-': {(0, -1), (0, 1)},
    'F': {(1, 0), (0, 1)},
    '7': {(1, 0), (0, -1)},
    'L': {(-1, 0), (0, 1)},
    'J': {(-1, 0), (0, -1)},
}

# reverse lookup, frozenset so it is keyable
dirs_to_pipe = {frozenset(dirs): ch for ch, dirs in pipe_dirs.items()}
dirs = {(-1, 0), (1, 0), (0, -1), (0, 1)}

class Solver(SolverCore):
    def can_put(self, grid, m, n, x, y):
        return 0 <= x < m and 0 <= y < n and grid[x][y] != '#'
    def is_known(self, grid, x, y):
        if grid[x][y] != '.':
            return None
    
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
    
        # handle known connections first
        if len(must_connect) == 2:
            return dirs_to_pipe[frozenset(must_connect)]
        
        if len(blocked) == 2:
            return dirs_to_pipe[frozenset(dirs - blocked)]
    
        return None
    def _solve(self, problem_input):
        grid = [list(line.strip()) for line in problem_input]
        m, n = len(grid), len(grid[0])
        
        queue = []
        
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if self.is_known(grid, i, j):
                    queue.append((i, j))
        
        while queue:
            c_x, c_y = queue.pop(0)
            
            known = self.is_known(grid, c_x, c_y)
            
            if known:
                grid[c_x][c_y] = known
            
                for dx, dy in dirs:
                    if self.can_put(grid, m, n, c_x + dx, c_y + dy):
                        queue.append((c_x + dx, c_y + dy))
        
        result = 0
        for i in range(m):
            for j in range(n):
                result += print_times.get(grid[i][j], 0) * (1 + i + 1000 * j)

        return result


solver = Solver(1853455)
solver.solve()