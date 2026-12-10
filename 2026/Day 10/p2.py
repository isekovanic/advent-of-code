import sys

sys.path.append('../../')
from Core import SolverCore
import heapq

# So this is a pretty textbook A* problem. Essentially, we can treat the entire group of
# robots as one entity that moves together (because they do). Trying a naive BFS will extremely
# quickly blow up the number of states in the queue.
#
# Instead, let's first calculate the distance from every point in each subregion to the shelter.
# This is what we'll actually use as our A* heuristic. The reason for this is the fact that it is
# in fact our best guess to what a certain "branch" of traversal will give us as a score. To explain
# this better, let us consider having 2 robots and the current number of steps being 5. If robot 1
# is 7 steps away from its shelter and robot 2 is 12 steps away from its shelter, we can conclude
# that the best possible, luckiest solution we could hypothetically find is 12 + 5 = 17. This is
# because from that particular step, there is no way for the traversal to end in sooner than 12
# steps (so robot 1 would have to either reach its shelter and stand still, knocking its head
# against a wall or move around and still end up there after 12 steps from where they are). This
# allows us to cut down on a ridiculous amount of traversal subtrees that the BFS would anyway
# encounter, because for the BFS approach every step has equal optimism.
#
# From there, we go on until all robots reach their respective shelters and at that point we are
# done.

dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
class Solver(SolverCore):
    def get_dists(self, grid, shelter):
        dists = { shelter: 0 }
        queue = [shelter]
        start = None
        
        while queue:
            r, c = queue.pop(0)
            
            if grid[r][c] == '@':
                start = (r, c)
            
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                
                if grid[nr][nc] != '#' and (nr, nc) not in dists:
                    dists[(nr, nc)] = dists[(r, c)] + 1
                    queue.append((nr, nc))
                    
        return start, dists

    def bfs(self, grid):
        starts = []
        robot_dists = []
        for i in range(len(grid)):
            for j in range(len(grid[0])):
                if grid[i][j] == 'S':
                    start, dists = self.get_dists(grid, (i, j))
                    starts.append(start)
                    robot_dists.append(dists)

        k = len(starts)
        starts = tuple(starts)
        h0 = max(robot_dists[i][starts[i]] for i in range(k))

        # priority queue state (f_score, steps, state)
        pq = [(h0, 0, starts)]
        visited = {starts}

        while pq:
            f, steps, curr = heapq.heappop(pq)

            if all(grid[cx][cy] == 'S' for cx, cy in curr):
                return steps

            for dx, dy in dirs:
                next = tuple((cx + dx, cy + dy) if grid[cx + dx][cy + dy] != '#' else (cx, cy) for cx, cy in curr)

                if next not in visited:
                    visited.add(next)
                    h = max(robot_dists[i][next[i]] for i in range(k))
                    heapq.heappush(pq, (steps + 1 + h, steps + 1, next))
        
        # should not happen
        return 0

    def _solve(self, problem_input):
        result = 1
        for region in problem_input:
            result *= self.bfs(region)
        return result

    def read_input(self, file):
        read_input = open(file, 'r')
        return [group.split('\n') for group in read_input.read().split('\n\n')]


solver = Solver(11424)
solver.solve()