import sys
from math import inf

sys.path.append('../../')

from Core import SolverCore

# So despite trying to act clever in p1 I had to parse the inputs after all in the end. Who'd
# have thought. :D
# Since the input space is infinite (even negative integers are valid), we can't bruteforce our
# way forward from every possible starting location ID. Instead, we can flip the problem around
# and work backward from our target output, 2026.
#
# Going backward is trivial on unconditional instructions. Let's take the last line as an example:
#
# `acc = acc + -359`
#
# To end up with 2026 after adding -359, the accumulator before this line could only have been
# one number: 2026 + 359 = 2385.
#
# Things get interesting when we hit a conditional instruction, like `acc = 4769 - acc if acc < 2385`.
# Now we don't know whether the instruction actually executed or got skipped, so we have to check
# both branches against the condition:
# 1. The `if` was taken: 4769 - prev = 2385 gives prev = 2384. Since 2384 < 2385 is true,
#    2384 is a valid previous state.
# 2. The `if` was NOT taken: the value stayed unchanged, so prev = 2385. Since 2385 < 2385 is
#    false, the instruction would indeed be skipped, making 2385 valid as well.
#
# Occasionally, neither branch satisfies the condition. For example, needing 95 after
#
# `acc = acc + 10 if acc > 90`
#
# in which case that branch simply hits a dead end and dies off.
#
# Now, since this is AoC after all the story doesn't quite end there. As we can get some foreshadowing
# from counting the number of conditional statements (which increase the number of possibilities
# exponentially), the number of variations we track can grow, really, really large.
#
# Tracking individual numbers in a set works fine for the test example, where it splits into
# 40 valid starting numbers. On the full puzzle input however, storing individual states blows
# up exponentially because millions of consecutive integers sit in solid, uninterrupted blocks.
#
# Now if we print the sorted states at each step, we'll immediately see that the valid numbers
# aren't scattered randomly but instead form huge, uninterrupted runs of consecutive integers with lots
# of overlapping intervals.
#
# The key observation is that neither `acc + X` nor `X - acc` ever creates "holes" in a range. They
# only shift or flip blocks of consecutive integers. Only an `if` condition slices a block. So
# instead of tracking millions of individual points, we track merged intervals `[lo, hi]` (starting
# with [(2026, 2026)]):
# - For an executed branch, we invert the range (`[lo - x, hi - x]` for addition, or `[x - hi, x - lo]`
#   for subtraction, since subtracting flips the order) and intersect it with the `if` range.
# - For a skipped branch, we keep `[lo, hi]` as-is and intersect it with the opposite of the `if` range.
# - We merge any overlapping or touching intervals (`lo <= prev_hi + 1`) after every instruction.
#
# Once we reach the top of the program, all remaining intervals are disjoint, so we just sum
# `hi - lo + 1` across every interval to get the exact count of valid location IDs.

class Solver(SolverCore):
    def merge_intervals(self, intervals):
        if not intervals:
            return []
        intervals.sort()
        merged = [intervals[0]]
        for lo, hi in intervals[1:]:
            prev_lo, prev_hi = merged[-1]
            if lo <= prev_hi + 1:
                merged[-1] = (prev_lo, max(prev_hi, hi))
            else:
                merged.append((lo, hi))
        return merged

    def parse_line(self, line):
        # returns (op, x, run_range, skip_range)
        tokens = line.split()
        op = '+' if tokens[2] == 'acc' else '-'
        x = int(tokens[4]) if op == '+' else int(tokens[2])

        if len(tokens) == 5:
            return op, x, (-inf, inf), None

        cmp_op, y = tokens[7], int(tokens[8])
        if cmp_op == '<':
            return op, x, (-inf, y - 1), (y, inf)
        else:
            return op, x, (y + 1, inf), (-inf, y)

    def intersect(self, a, b):
        lo = max(a[0], b[0])
        hi = min(a[1], b[1])
        return (lo, hi) if lo <= hi else None

    def _solve(self, problem_input):
        instructions = [self.parse_line(line) for line in problem_input if line.strip()]

        #, just so i can represent it more easily
        intervals = [(2026, 2026)]

        for op, x, run_range, skip_range in reversed(instructions):
            next_intervals = []
            for lo, hi in intervals:
                # instruction was executed
                prev = (lo - x, hi - x) if op == '+' else (x - hi, x - lo)
                if valid := self.intersect(prev, run_range):
                    next_intervals.append(valid)

                # instruction was skipped
                if skip_range and (skipped := self.intersect((lo, hi), skip_range)):
                    next_intervals.append(skipped)

            intervals = self.merge_intervals(next_intervals)

        # sum lengths of all disjoint intervals
        return sum(hi - lo + 1 for lo, hi in intervals)


solver = Solver(40)
solver.solve()
