import sys

sys.path.append('../../')

from Core import SolverCore

dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
class Solver(SolverCore):
    def bfs(self, grid):
        starts = set([])
        
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if grid[i][j] == '@':
                    starts.add((i, j))
        result = 0
        for start in starts:
            queue = [(start, 0)]
            visited = set([])
            
            while queue:
                curr, steps = queue.pop(0)
                
                if curr in visited:
                    continue
                
                visited.add(curr)
                cx, cy = curr
                
                if grid[cx][cy] == 'S':
                    result += steps
                    break
                
                for dx, dy in dirs:
                    nx, ny = cx + dx, cy + dy
                    
                    if grid[nx][ny] != '#' and (nx, ny) not in visited:
                        queue.append(((nx, ny), steps + 1))
        
        return result
        
    def _solve(self, problem_input):
        result = 1
        for region in problem_input:
            result *= self.bfs(region)

        return result
    
    def read_input(self, file):
        read_input = open(file, 'r')
        return [group.split('\n') for group in read_input.read().split('\n\n')]


solver = Solver(48384)
solver.solve()