import sys

sys.path.append('../../')

from Core import SolverCore

cache = {}
class Solver(SolverCore):
    def calculate_graph(self, graph, point):
        global cache
        
        if point in cache:
            return cache[point]
        
        location = graph[point]
        
        if 'at' in location:
            coordinates = tuple([int(x) for x in location[3:].split(',')])
            cache[point] = coordinates
            
            return coordinates
        elif 'from' in location:
            c, f = location.split(' from ')
            c = tuple([int(x) for x in c.split(',')])
            f_c = self.calculate_graph(graph, f)
            
            coordinates = (c[0] + f_c[0], c[1] + f_c[1])
            cache[point] = coordinates
            
            return coordinates
        
        p1, p2 = location[8:].split(' and ')
        
        p1_c = self.calculate_graph(graph, p1)
        p2_c = self.calculate_graph(graph, p2)
        
        coordinates = ((p1_c[0] + p2_c[0]) // 2, (p1_c[1] + p2_c[1]) // 2)
        
        cache[point] = coordinates
        
        return coordinates
    def _solve(self, problem_input):
        global cache
        
        cache = {}
        graph = {}
        
        for line in problem_input:
            x, y = line.strip().split(' is ')
            graph[x] = y
        
        result = self.calculate_graph(graph, 'SHOVEL')

        return f'{result[0]},{result[1]}'

solver = Solver('10185,13797')
solver.solve()