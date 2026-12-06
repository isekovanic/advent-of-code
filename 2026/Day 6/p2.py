import sys

sys.path.append('../../')

from Core import SolverCore
from collections import defaultdict

# Very interesting problem. So before solving it, let's get some observations out of the way.
#
# Let us first denote what the problem means when we are asked for the correct grid "orientation".
# It essentially asks us to translate the graph described in the rules to coordinates on a
# Cartesian plane. However, the problem here is that we do not particularly know where the grid
# begins in terms of the plane. Here is where the orientation comes in. The grid can be put on the
# plane in 8 distinct ways, those being 2 reflections and 4 rotations (for eachn reflection). In theory
# we could rotate the grid an infinite number of times, however since the Cartesian coordinates are
# always integers the rotations must always be 90deg (so the 4 are 0, 90, 180 and 270 degree rotations
# respectively). Reflections are just normal transpositions of the grid so they get 4 additional rotations.
# For example, here are all 8 possible variants of the test input grid:
#
# Normal
# 3--8--7      7--5--2      2--9--4      4--1--3
# |  |  |      |  |  |      |  |  |      |  |  |
# 1--6--5      8--6--9      5--6--1      9--6--8
# |  |  |      |  |  |      |  |  |      |  |  |
# 4--9--2      3--1--4      7--8--3      2--5--7
#
# Transposed
# 2--5--7      7--8--3      3--1--4      4--9--2
# |  |  |      |  |  |      |  |  |      |  |  |
# 9--6--8      5--6--1      8--6--9      1--6--5
# |  |  |      |  |  |      |  |  |      |  |  |
# 4--1--3      2--9--4      7--5--2      3--8--7
#
# Secondly, since we figured out above that the grid must always sit "upright" on the plane, we don't
# particularly care about matching the 3 pinned points exactly immediately. Instead, we can pick a more
# convenient point (like (0, 0)) to pin and work our way reconstructing the grid from there. When we arrive
# to a solution, we can always apply translation to the entire grid and the 3 pinned points WLOG. Then we
# can directly check if the coordinates of the 3 points match, since they are non collinear.
#
# Finally, similar to how we denoted corners in P1 we can also denote sides here as points with only 3 neighbours.
#
# So how do we build each variant ?
#
# We start by picking a corner and pinning it to (0, 0) of the plane, giving us our bottom left point each time. Instead
# of applying rotations manually (and me inevitably butchering that), we can simply pick each corner independently and
# this will result in all 4 rotations generated for the given reflection.
# Since reflections are just normal transpositions, all we need to do is also pick which neighbour we'll use for (0, 1).
# Using each neighbour variant provides us with the other reflection.
# So with this, we can define each variant's "signature" as (bottom_left_point, right_neighbour). As an example, here are
# all variant signatures for the test input (corresponding to the ones above):
#
# Normal
# - (4, 9)
# - (3, 1)
# - (7, 8)
# - (2, 5)
#
# Transposed
# - (4, 1)
# - (2, 9)
# - (7, 5)
# - (3, 8)
#
# With this, we have everything we need to solve the problem. The solution works as follows:
# 1. We pick a corner for the bottom left point
# 2. We pick its immediate right neighbour from its 2 neighbours
# 3. We calculate the first row (since we now have the direction of it)
# 4. We run a BFS that calculates all following rows (each time it's the only neighbour not
#    yet calculated left, as all previous ones have already been managed)
# 5. We calculate the translation from one of the points (can be any one) and check if the
#    variant holds
#
# With that, we get the only variant that is correct for the pinned signature points and so we just find its projected
# point.

corners = set([])
sides = set([])

pinned = {
    '1': (47, 30),
    '2': (29, 59),
    '3': (56, 35)
}
final_point = 2026
# uncomment for test input
# pinned = {
#     '1': (11, 20),
#     '2': (10, 22),
#     '3': (12, 20)
# }
# final_point = 7
class Solver(SolverCore):
    
    def build_grid(self, graph, corner, right_neighbour):
        grid = { corner: (0, 0), right_neighbour: (0, 1) }
        
        # calculate first row
        current = right_neighbour
        while True:
            if current in corners:
                break
            
            for neighbour in graph[current]:
                if neighbour not in grid and (neighbour in sides or neighbour in corners):
                    x, y = grid[current]
                    grid[neighbour] = (x, y + 1)
                    current = neighbour
                    break
        
        # calculate the rest of the rows
        queue = list(grid.keys())
        
        while queue:
            current = queue.pop(0)
            
            for neighbour in graph[current]:
                if neighbour not in grid.keys():
                    x, y = grid[current]
                    grid[neighbour] = (x + 1, y)
                    queue.append(neighbour)
        
        return grid
        
    def _solve(self, problem_input):
        global corners
        global sides
        
        graph = defaultdict(list)
        corners = set([])
        sides = set([])
        
        for line in problem_input:
            line = line.strip()
            
            f, t = line.split('-')
            t = t.split(',')
            
            graph[f] += t
            for pt in t:
                graph[pt] += [f]
        
        for point, neighbours in graph.items():
            if len(neighbours) == 2:
                corners.add(point)
            
            if len(neighbours) == 3:
                sides.add(point)
                
        for corner in corners:
            for c_neighbour in graph[corner]:
                grid = self.build_grid(graph, corner, c_neighbour)
                
                # calculate displacement
                dx = pinned['1'][0] - grid['1'][0]
                dy = pinned['1'][1] - grid['1'][1]
    
                if all((grid[k][0] + dx, grid[k][1] + dy) == target for k, target in pinned.items()):
                    fx, fy = grid[str(final_point)]
                    return f'{fx + dx},{fy + dy}'
        
        # should not happen
        return -1


solver = Solver('12,22')
solver.solve()