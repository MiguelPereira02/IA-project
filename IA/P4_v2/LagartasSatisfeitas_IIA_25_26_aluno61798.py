def csp_possivel_solucao(lagartas, alcancaveis):
    variables = lagartas
    domains = {l: alcancaveis.get(l, []) for l in variables}
    neighbors = {v: [] for v in variables}
    
    for v in variables:
        for u in variables:
            if v != u:
                if not set(domains[v]).isdisjoint(domains[u]):
                    neighbors[v].append(u)
                    
    return CSP(variables, domains, neighbors, lambda A, a, B, b: a != b)

def possivel_solucao(lagartas, alcancaveis):
    return backtracking_search(csp_possivel_solucao(lagartas, alcancaveis), inference=forward_checking)

def csp_encontra_alcancaveis_1maca(s, goal):
    variables = [(x, y) for x in range(s.dim[0]) for y in range(s.dim[1]) 
                 if (x, y) not in s.walls and (x, y) not in s.initial['body']]
    
    supports = set(s.walls) | set(s.initial['body']) | set(s.initial['heads'])
    obstacles = set(s.initial['heads'])
    vars_set = set(variables)

    directed = {v: [] for v in variables}
    for x, y in variables:
        is_supported = (x, y-1) in supports or (x, y-1) in vars_set
        
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            u = (x + dx, y + dy)
            if u in vars_set and u not in obstacles:
                if is_supported or dy == -1:
                    directed[(x, y)].append(u)

    can_reach_goal = {goal}
    queue = [goal]
    
    reverse = {v: [] for v in variables}
    for v in variables:
        for u in directed[v]:
            reverse[u].append(v)
            
    while queue:
        curr = queue.pop(0)
        for prev in reverse[curr]:
            if prev not in can_reach_goal:
                can_reach_goal.add(prev)
                queue.append(prev)
    domains = {}
    for v in variables:
        if v == goal: domains[v] = [1]
        elif v in can_reach_goal: domains[v] = [0, 1]
        else: domains[v] = [0]
    neighbors = {v: [] for v in variables}
    for v in variables:
        if v in can_reach_goal:
            for u in directed[v]:
                if u in can_reach_goal:
                    if u not in neighbors[v]: neighbors[v].append(u)
                    if v not in neighbors[u]: neighbors[u].append(v)

    return CSP(variables, domains, neighbors, lambda X, x, Y, y: x == y)

def encontra_alcancaveis_1maca(s, goal):
    r = backtracking_search(csp_encontra_alcancaveis_1maca(s, goal), order_domain_values=lambda v, a, c: sorted(c.choices(v)), inference=forward_checking)
    return {} if r is None else r

def encontra_alcancaveis_todas_macas(s):
    res = {v: [] for v in [(x, y) for x in range(s.dim[0]) for y in range(s.dim[1]) if (x, y) not in s.walls and (x, y) not in s.initial['body']]}
    for goal in sorted(list(s.goal)):
        for pos, val in encontra_alcancaveis_1maca(s, goal).items():
            if val == 1: res[pos].append(goal)
    return res