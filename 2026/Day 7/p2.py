import sys

sys.path.append('../../')

from Core import SolverCore
from fractions import Fraction

# It would appear AoC is the one time a year I get to use Gaussian elimination :D
#
# In p1, we could evaluate the dependency graph top down using simple recursion with memoization.
# In p2 however, the target location 'X' never appears on the left hand side of a rule and it
# only appears inside relative rules (i.e `KBH is +9,+9 from X`) and several locations are
# defined multiple times by different rules that bridge separate branches together. Instead of
# writing bidirectional propagation or cycle resolution, we can treat the entire input as a
# system of linear equations and solve it using Gaussian elimination and converting the system
# to its RREF.
#
# Since we already had an AoC problem last year that also relied on a similar approach, here we
# reuse and modify it slightly to fit the constraints of the puzzle. The RREF engine is adapted
# directly from my 2025 Day 10 Part 2 solution (`advent-of-code/2025/Day 10/p2.py`). You can read
# the full writeup/explanation there for more semantic details.
#
# Here's what changed though:
# - In 2025 Day 10, every variable in an equation had a coefficient of 1. Here, equations take
#   `(var_name, coeff)` pairs so we can represent coefficients like 2 and -1 (needed for the
#   "between" midpoint equations).
# - Because X and Y coordinates are independent of each other, we store two RHS vectors instead
#   of one and mirror all row swaps, scaling and eliminations across both `bx` and `by` simultaneously
#   while reducing matrix `A` once as normal. There might be some cleverer way to do this, but I found
#   it simplest to separate the two.
# - In the 2025 implementation, free variables required bounded DFS search with non negativity/integer
#   constraints. Here, disconnected "noise" instructions simply become free columns that we ignore,
#   while our target `'X'` is uniquely constrained and so we just look up `'X'`'s pivot row.
#
# In retrospect I think I spent more time modifying the old solutiuon than it would've taken me to
# handwrite a new one, but whatever.
#
# Now the only thing left to do is find a way to convert each rule in the input to some linear equational
# representation.
#
# Since X and Y share the exact same coefficients on the left hand side, we can represent each rule
# as a 3-tuple of `([(var_name, coeff), ...], rhs_x, rhs_y)`, where the list holds all non zero terms
# and `rhs_x` / `rhs_y` are the constant values for each axis. To build those terms, we just rearrange
# each rule so all variables sit on the left and all constants sit on the right:
#
# - `A is at cx,cy` is already in standard form, so `1 * A = (cx, cy)`, which gives us `([(A, 1)], cx, cy)`.
# - `A is +dx,+dy from B` means `A = B + (dx, dy)`. Moving `B` over gives us `1 * A - 1 * B = (dx, dy)`,
#   which maps to `([(A, 1), (B, -1)], dx, dy)`.
# - `M is between A and B` means `M = (A + B) / 2`. Multiplying through by 2 to avoid fractions and
#   moving everything left gives `2 * M - 1 * A - 1 * B = (0, 0)`, so we store `([(M, 2), (A, -1), (B, -1)], 0, 0)`.
#
# Once every line is parsed into that format, we populate matrix `A` along with `bx` and `by`, run
# the RREF reduction and let the elimination do all the heavy lifting. Any duplicate rules cancel
# themselves out into zero rows, any unrelated branches stay as free variables and `'X'` reduces
# down to a clean pivot row where we can just read off `(int(bx[r]), int(by[r]))` directly.

class Solver(SolverCore):
    def solve_system(self, equations, target):
        # 1) Collect variable names and build A, b
        var_names = sorted({name for terms, _, _ in equations for name, _ in terms})
        n = len(var_names)
        if n == 0:
            return {}, 0
    
        name_to_idx = {v: i for i, v in enumerate(var_names)}
        m = len(equations)
    
        A = [[Fraction(0) for _ in range(n)] for _ in range(m)]
        bx = [Fraction(0) for _ in range(n)]
        by = [Fraction(0) for _ in range(n)]
    
        for i, (terms, rx, ry) in enumerate(equations):
            for nm, coeff in terms:
                A[i][name_to_idx[nm]] += Fraction(coeff)
            bx[i] = Fraction(rx)
            by[i] = Fraction(ry)
    
        # 2) RREF to express pivot vars in terms of free vars
        row = 0
        pivot_cols = [-1] * m
    
        for col in range(n):
            # find pivot row
            pivot = None
            for r in range(row, m):
                if A[r][col] != 0:
                    pivot = r
                    break
            if pivot is None:
                continue
    
            # swap pivot into current row
            A[row], A[pivot] = A[pivot], A[row]
            bx[row], bx[pivot] = bx[pivot], bx[row]
            by[row], by[pivot] = by[pivot], by[row]
    
            # normalize pivot row
            fac = A[row][col]
            A[row] = [v / fac for v in A[row]]
            bx[row] /= fac
            by[row] /= fac
    
            # eliminate this column in all other rows
            for r in range(m):
                if r != row and A[r][col] != 0:
                    fac2 = A[r][col]
                    A[r] = [A[r][c] - fac2 * A[row][c] for c in range(n)]
                    bx[r] -= fac2 * bx[row]
                    by[r] -= fac2 * by[row]
    
            pivot_cols[row] = col
            row += 1
            if row == m:
                break
        
        pivot_row_by_col = {c: r for r, c in enumerate(pivot_cols) if c != -1}
        r = pivot_row_by_col[name_to_idx[target]]
    
        return int(bx[r]), int(by[r])
    def _solve(self, problem_input):
        equations = []

        for line in problem_input:
            point, location = line.strip().split(' is ')

            if location.startswith('at '):
                cx, cy = [int(x) for x in location[3:].split(',')]
                equations.append(([(point, 1)], cx, cy))

            elif ' from ' in location:
                c, f = location.split(' from ')
                dx, dy = [int(x) for x in c.split(',')]
                equations.append(([(point, 1), (f, -1)], dx, dy))

            elif location.startswith('between '):
                p1, p2 = location[8:].split(' and ')
                equations.append(([(point, 2), (p1, -1), (p2, -1)], 0, 0))

        rx, ry = self.solve_system(equations, 'X')

        return f'{rx},{ry}'

# the test sample case has no 'X', so it will always fail
solver = Solver('10185,13797')
solver.solve()