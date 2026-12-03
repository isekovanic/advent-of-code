import sys

sys.path.append('../../')

from Core import SolverCore

# Instead of running all possible combinations of 4 points, we can instead optimize significantly
# by simply picking 2 points that anyway lie on the same row. This is anyway required as tilted
# squares do not count here specifically. From those 2 points we can infer the other 2 potential
# sides and check if there are points at all that are trees inside of there.
class Solver(SolverCore):
    def euclidean(self, p1, p2):
        return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
    def check_square(self, points):
        xs = sorted({p[0] for p in points})
        ys = sorted({p[1] for p in points})

        return len(xs) == 2 and len(ys) == 2 and (xs[1] - xs[0]) == (ys[1] - ys[0]) > 0
    def _solve(self, problem_input):
        grid = [line.strip() for line in problem_input]
        trees = []
        
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if problem_input[i][j] == '#':
                    trees.append((i, j))
        
        result = 0
        
        for r in range(len(grid)):
          cols = [c for c, ch in enumerate(grid[r]) if ch == '#']
    
          for i in range(len(cols)):
            c1 = cols[i]
            for j in range(i + 1, len(cols)):
              c2 = cols[j]
              side = c2 - c1
    
              if r + side >= len(grid):
                break
    
              if grid[r + side][c1] == '#' and grid[r + side][c2] == '#':
                result += 1


        return result


solver = Solver(2)
solver.solve()