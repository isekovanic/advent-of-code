import sys

sys.path.append('../../')

from Core import SolverCore
import re
import heapq

# So, this problem was solved using some "exploratative surgery" of sorts, as is the custom for
# AoC problems in general. As far as my brain can comprehend, I don't believe a generic solution
# actually exists if the test cases weren't crafted very, very carefully.
#
# So at first glance, expanding a 19x19 grid 8 times and then deploying every tile into another
# 19x19 mundane maze gives us a final map of 19^9 x 19^9 (roughly 322 billion by 322 billion).
# Needless to say, building that grid in memory or running a standard BFS on it is not happening.
#
# Instead, let's look at what a mundane room actually is. Every single mundane room has 4 outer
# doors (top, right, bottom, left), always sitting right in the middle of each wall. Rather than
# dealing with `#` and `.` characters at every recursion depth, we can abstract each room into a
# small "cheat-sheet" of shortest path weights between its 4 doors. Once we precompute those
# pairwise distances for every room type using a quick BFS on the mundane grids, we never have to
# look at walls or floors again.
#
# Now, if we try to scale this up naively, we run into an obvious problem. At recursion level 1, a
# 19x19 block of rooms doesn't just have 1 door per side anymore, but instead it has 19 doors per
# side. At level 2 it has 361 doors per side and by level 8 the boundary states blow up exponentially
# again. Sadge.
#
# However, if we actually expand the grids for level 1 and level 2 and inspect all boundary
# connections across all 4 walls, a massive simplification jumps out. None of the off center doors
# ever connect across a block ! Every off center entrance hits a dead end and ONLY the exact
# center door on each of the 4 walls ever participates in valid paths through an expanded room.
# Again I have no way of proving this, but I left the exploratative code in a and it can be run
# on any input. Fair warning, it's super slow and will struggle past depth 2. :D
#
# Now why does this happen ? Beats me. There *some* hints that this might be the case, even if we
# look at the test input. We can see that the paths in the expanded variants generally have a
# downwards or a descending momentum (as if they're sinking). This kind of hints I guess that they
# might end up being invalid (most of them). But this is of course no proof.
#
# This means that an expanded room at ANY recursion depth is structurally identical to a level 0
# mundane room. It still just reduces to 4 outer center ports (top, right, bottom, left) with
# shortest-path weights between them. Instead of expanding the map, we can just recursively expand
# our cheat sheet. We can think of this as a grid where instead of `#` and `.` tiles, each cell
# simply holds another already solved sub grid. Since all possible entry to exit combinations for
# those sub grids are already known, we can skip a massive amount of computation.
#
# For example, after 2 expansions on the sample input, our cheat sheet already tells us that:
# - Room `2` connects `left <-> top` and `right <-> bottom` in 624 steps (and blocks everything else)
# - Room `t` connects `left <-> bottom` and `right <-> top` in 624 steps
# - Room `9` is a complete dead end (`{}`) where no outer door reaches any other outer door.
#
# So when we step up to level 3 and see a `2` sitting right next to a `t` inside a template, we
# don't care about the 15,625 x 15,625 characters inside each of them. If we enter `2` from the
# bottom, we immediately jump to its right door for 624 steps, pay +1 step to cross the doorway
# into `t`'s left door and immediately jump to `t`'s bottom door for another 624 steps, covering
# tens of thousands of grid cells in two dictionary lookups.
#
# Starting from the level 0 mundane distances, each step up takes a room's 19x19 recursive template,
# plugs in the previous level's cheat sheet as the internal traversal weights for each sub room
# (plus 1 step whenever we cross a doorway into an adjacent sub-room) and runs Dijkstra between
# the 4 outer center ports to generate the next level's cheat sheet.
#
# Repeating this cheat-sheet expansion 9 times (once for the initial recursive grid of T, plus the
# 8 recursive expansions) gives us the exact shortest distance from T's left door to T's right
# door pretty quickly.


top, right, bottom, left = 0, 1, 2, 3
dirs = [
    (-1, 0, top, bottom),
    (0, 1, right, left),
    (1, 0, bottom, top),
    (0, -1, left, right),
]

class Solver(SolverCore):

    # def expand_grid(self, rooms, start_room='T', expansions=1):
    #     grid = [row[:] for row in rooms[start_room][0]]
    #
    #     for _ in range(expansions):
    #         n = len(grid)
    #         sub_n = len(rooms[start_room][0])
    #         new_grid = [['' for _ in range(n * sub_n)] for _ in range(n * sub_n)]
    #         for r in range(n):
    #             for c in range(n):
    #                 template = rooms[grid[r][c]][0]
    #                 for sr in range(sub_n):
    #                     for sc in range(sub_n):
    #                         new_grid[r * sub_n + sr][c * sub_n + sc] = template[sr][sc]
    #         grid = new_grid
    #
    #     n = len(grid)
    #     mun_n = len(rooms[start_room][1])
    #     final_grid = [['#' for _ in range(n * mun_n)] for _ in range(n * mun_n)]
    #     for r in range(n):
    #         for c in range(n):
    #             mun = rooms[grid[r][c]][1]
    #             for mr in range(mun_n):
    #                 for mc in range(mun_n):
    #                     final_grid[r * mun_n + mr][c * mun_n + mc] = mun[mr][mc]
    #
    #     return final_grid
    #
    # def inspect_all_walls(self, grid):
    #     H, W = len(grid), len(grid[0])
    #
    #     left_doors = [(r, 0) for r in range(H) if grid[r][0] == '.']
    #     right_doors = [(r, W - 1) for r in range(H) if grid[r][W - 1] == '.']
    #     top_doors = [(0, c) for c in range(W) if grid[0][c] == '.']
    #     bottom_doors = [(H - 1, c) for c in range(W) if grid[H - 1][c] == '.']
    #
    #     all_doors = {
    #         **{pos: f'L[{i}]' for i, pos in enumerate(left_doors)},
    #         **{pos: f'R[{i}]' for i, pos in enumerate(right_doors)},
    #         **{pos: f'T[{i}]' for i, pos in enumerate(top_doors)},
    #         **{pos: f'B[{i}]' for i, pos in enumerate(bottom_doors)},
    #     }
    #
    #     for start_pos, label in all_doors.items():
    #         q = [(start_pos, 0)]
    #         visited = {start_pos}
    #         reached = {}
    #
    #         while q:
    #             (r, c), dist = q.pop(0)
    #             if (r, c) in all_doors and (r, c) != start_pos:
    #                 reached[all_doors[(r, c)]] = dist
    #             for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
    #                 nr, nc = r + dr, c + dc
    #                 if 0 <= nr < H and 0 <= nc < W and grid[nr][nc] == '.' and (nr, nc) not in visited:
    #                     visited.add((nr, nc))
    #                     q.append(((nr, nc), dist + 1))
    #
    #         if reached:
    #             print(f'{label} -> {reached}')

    def compute_level0_cheatsheet(self, rooms):
        cheatsheet = {}
        for name, (_, mun) in rooms.items():
            H, W = len(mun), len(mun[0])
            mid_r, mid_c = H // 2, W // 2
            doors = {
                top: (0, mid_c),
                right: (mid_r, W - 1),
                bottom: (H - 1, mid_c),
                left: (mid_r, 0),
            }
            door_to_port = {pos: port for port, pos in doors.items()}

            dist_map = {p: {} for p in range(4)}
            for start_port, start_pos in doors.items():
                q = [(start_pos, 0)]
                visited = {start_pos}
                while q:
                    (r, c), d = q.pop(0)
                    if (r, c) in door_to_port:
                        dist_map[start_port][door_to_port[(r, c)]] = d
                    for dr, dc, _, _ in dirs:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < H and 0 <= nc < W and mun[nr][nc] == '.' and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            q.append(((nr, nc), d + 1))

            cheatsheet[name] = dist_map
        return cheatsheet

    def expand_cheatsheet(self, rooms, prev_cheatsheet):
        next_cheatsheet = {}
        for name, (rec, _) in rooms.items():
            N = len(rec)
            mid = N // 2
            outer_doors = {
                top: (0, mid, top),
                right: (mid, N - 1, right),
                bottom: (N - 1, mid, bottom),
                left: (mid, 0, left),
            }
            target_lookup = {state: port for port, state in outer_doors.items()}

            dist_map = {p: {} for p in range(4)}
            for start_port, start_state in outer_doors.items():
                pq = [(0, start_state[0], start_state[1], start_state[2])]
                best = {start_state: 0}

                while pq:
                    cost, r, c, port = heapq.heappop(pq)
                    if cost > best.get((r, c, port), float('inf')):
                        continue

                    if (r, c, port) in target_lookup:
                        dist_map[start_port][target_lookup[(r, c, port)]] = cost

                    # traverse internally through sub room's precomputed port weights
                    room_type = rec[r][c]
                    for exit_port, internal_cost in prev_cheatsheet[room_type][port].items():
                        if exit_port == port:
                            continue
                        new_cost = cost + internal_cost
                        if new_cost < best.get((r, c, exit_port), float('inf')):
                            best[(r, c, exit_port)] = new_cost
                            heapq.heappush(pq, (new_cost, r, c, exit_port))

                    # step across the doorway (+1 step) into the neighboring sub room
                    dr, dc, out_port, in_port = dirs[port]
                    if port == out_port:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < N and 0 <= nc < N:
                            new_cost = cost + 1
                            if new_cost < best.get((nr, nc, in_port), float('inf')):
                                best[(nr, nc, in_port)] = new_cost
                                heapq.heappush(pq, (new_cost, nr, nc, in_port))

            next_cheatsheet[name] = dist_map
        return next_cheatsheet

    def _solve(self, problem_input, expansions=8):
        cheatsheet = self.compute_level0_cheatsheet(problem_input)

        # 0 expansions = T's recursive grid deployed in mundane mode (1 cheatsheet expansion)
        for _ in range(expansions + 1):
            cheatsheet = self.expand_cheatsheet(problem_input, cheatsheet)

        return cheatsheet['T'][left][right]

    def read_input(self, file):
        with open(file, 'r') as f:
            text = f.read().strip()

        rooms = {}
        blocks = re.split(r'Room "(.)":\s*', text)[1:]
        for i in range(0, len(blocks), 2):
            name = blocks[i]
            parts = blocks[i + 1].strip().split('\n\n')
            rec_grid = [list(line.strip()) for line in parts[0].splitlines()]
            mun_grid = [list(line.strip()) for line in parts[1].splitlines()]
            rooms[name] = (rec_grid, mun_grid)
        return rooms


solver = Solver(19472200)
solver.solve()
