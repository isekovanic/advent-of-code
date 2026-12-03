import sys

sys.path.append('../../')

from Core import SolverCore

from collections import defaultdict
import itertools

# Similarly to part 1, we do not want to naively find all combinations of 4 points that appear
# in the grid. Instead, we can follow up on the idea from p1 and do an additional check for
# square viability. By geometry, any two segments with the exact same length and midpoint
# form the diagonals of a rectangle. This means that we can greatly cut down the number of
# iterations and find quadruplets of points that are guaranteed to form a square WLOG. So, in
# other words we are looking for diagonals instead of same axes points. Then we just compare
# those localized (confirmed) square diagonals and check side equality as well.
class Solver(SolverCore):
    def euclidean(self, p1, p2):
        return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2

    def check_square(self, points):
        s1, s2, s3, s4, d1, d2 = sorted(self.euclidean(p1, p2) for p1, p2 in itertools.combinations(points, 2))
        return s1 > 0 and s1 == s2 == s3 == s4 and d1 == d2
    def _solve(self, problem_input):
        grid = [line.strip() for line in problem_input]
        trees = []
        
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if problem_input[i][j] == '#':
                    trees.append((i, j))
    
        # group all points by (dist, midpoint), dict in case pairs share lengths
        diagonals = defaultdict(list)
        for i in range(len(trees)):
          for j in range(i + 1, len(trees)):
            p1, p2 = trees[i], trees[j]
            dist = self.euclidean(p1, p2)
            midpoint = (p1[0] + p2[0], p1[1] + p2[1])
            diagonals[(dist, midpoint)].append((p1, p2))
    
        # and now check all pairs of diagonals that share the same length and center
        result = 0
        for pairs in diagonals.values():
          for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
              p1, p2 = pairs[i]
              p3, p4 = pairs[j]
              if self.check_square([p1, p2, p3, p4]):
                result += 1
    
        return result


solver = Solver(4)
solver.solve()