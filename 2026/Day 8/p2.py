import sys

sys.path.append('../../')

from Core import SolverCore
import math

# Fun one !
#
# So we can immediately figure out that generating the string forward is pretty ridiculous
# (impossible at ~10^14 anyway) so we need to take a different approach. An observation we
# can immediately make (or at least I did it this way) by printing the first 100 seeds or
# so is going to be that past the initial seed's length, we begin seeing a lot of repeating
# patterns. Not quite the same strings, but similarities emerging. This kind of makes sense
# if we think about it, considering that that once the sliding read window moves past the initial
# seed it starts reading over the previously appended chunks, reversing the already reversed
# pieces back into their original order. As the steps grow larger, this becomes more prominent.
#
# More importantly, this highlights a core property of the algorithm of the entire flow, that no
# new characters are ever created after step 0. Every character at a huge index like 10^14 is just
# a reversed copy of some character from an earlier step. So instead of building the string forward,
# we can work backward from a target index idx until we land back inside the original seed. And
# we can do this for every index that we're supposed to find independently.
#
# So let's start by finding into which step T's chunk the index idx belongs to.
# Before step T runs, steps [1, .. (T - 1)] have added exactly T * (T - 1) / 2 characters after
# the initial seed of length L. In other words, given k = idx - L we're looking for the largest
# T such that
#
# T * (T - 1) // 2 <= k
#
# and so with some algebra we get
#
# T = (1 + isqrt(8 * k + 1)) // 2
#
# Next, we want to see what is the offset of idx within the chunk it belongs to. Since this directly
# correlates to an index to where the chunk was sliced from, we need to know where it lands exactly
# as it'll be the same distance from the end of the initial slice.
#
# Because step T's chunk starts right after the initial seed and all previous chunks, its starting
# index is L + T * (T - 1) // 2. Subtracting that from idx gives us our offset inside the chunk
#
# offset = idx - L - T * (T - 1) // 2
#
# Now we just need to reverse the slice mapping. In step T, the seeding algorithm takes T characters
# starting at index T - 1, which means the slice spans from T - 1 up to (T - 1) + T - 1 originally
# (or simply 2T - 2) inclusive. Because that slice was reversed when appended, an offset of 0 comes from
# the very end of the slice (2T - 2), and each step further into the chunk moves us one index backward
# from that end. In other words, the character at index idx must be equal to
#
# prev_idx = 2 * T - 2 - offset
#
# Now since this will likely not land us immediately within the range of the seed, we just repeat the process
# with prev_idx until we fall below L and land straight inside the original seed. Since each jump shrinks
# our index from N down to roughly 2 * sqrt(2N), even an index around 10^14 takes fewer than 10 jumps to resolve.
# And so ironically the problem is solved in a couple of lines of code.

class Solver(SolverCore):
    def backtrack(self, idx, seed):
        seed_l = len(seed)
        
        if idx < seed_l:
            return seed[idx]
        
        k = idx - seed_l
        step = (1 + math.isqrt(8 * k + 1)) // 2
        offset = idx - seed_l - step * (step - 1) // 2
        
        prev_idx = 2 * step - 2 - offset
        
        return self.backtrack(prev_idx, seed)
    def _solve(self, problem_input):
        seed, start, length = [x.strip().split(': ')[1] for x in problem_input]
        start = int(start) + 100000000000000
        length = int(length)
        
        result = ''
        
        for i in range(start - 1, start + length - 1):
            result += self.backtrack(i, seed)
        
        return result


solver = Solver('edebcaac')
solver.solve()