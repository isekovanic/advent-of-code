import sys

sys.path.append('../../')

from Core import SolverCore
from collections import defaultdict

# Since the rules describe a full grid (as in the problem statement as well), we can
# find the middle point as the one that's always going to be the equal distance from
# its corners. We define a corner as a point which has only 2 neighbours (there are
# always going to be 4 of these, we just need to make sure we look for them after we
# have constructed the graphs).
#
# Once we have these, we just run a normal BFS since the distances are always 1 anyway
# and the point which has the same distance towards all 4 corners is surely going to be
# the middle.

corners = set([])
class Solver(SolverCore):
    def is_middle(self, graph, start):
        distances = defaultdict(int)
        queue = [(start, 0)]
        visited = { start }
        
        while queue:
            curr, curr_dist = queue.pop(0)
            
            for point in graph.get(curr, []):
                if point in visited:
                    continue
                
                distances[point] = curr_dist + 1
                visited.add(point)
                
                queue.append((point, curr_dist + 1))
        
        corner_distances = {distances[c] for c in corners}
        
        return len(corner_distances) == 1
        
    def _solve(self, problem_input):
        global corners
        
        graph = defaultdict(list)
        corners = set([])
        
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
                
        for point in graph.keys():
            if self.is_middle(graph, point):
                return point

        # should not happen
        return -1


solver = Solver(6)
solver.solve()