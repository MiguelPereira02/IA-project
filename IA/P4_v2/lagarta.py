from searchPlus_better import *
from csp_v3 import *
from itertools import product, combinations
import copy

line1 = "= = = = = = =\n"
line2 = "= x . . . . =\n"
line3 = "= . . . = . =\n"
line4 = "= . . . = . =\n"
line5 = "= = = . = . =\n"
line6 = "= @ . . . . =\n"
line7 = "= = = = = = =\n"
grelha = line1 + line2 + line3 + line4 + line5 + line6 + line7

def manhattan(p,q):
    (x1,y1) = p
    (x2,y2) = q
    return abs(x1-x2) + abs(y1-y2)

class EstadoLagarta(dict): 

    def __hash__(self):
        body_sorted = tuple(sorted(self['body']))
        heads = tuple(self['heads'])
        efforts = tuple(self['efforts'])
        return hash((body_sorted, heads, efforts))
    
    def __lt__(self,other):
        """Um estado é sempre menor do que qualquer outro, para desempate na fila de prioridades"""
        return True

class MundoLagarta(Problem):

    def process_txt(self, grid):
        data = {'walls': set(), 'apples': [], 'body': set(), 'heads': []}
        lines = grid.split('\n')
        # atenção que a primeira linha é a de cima, mas queremos que essa seja
        # a linha y=len(lines)-1 e que a de baixo seja a linha y=0
        # então vamos inverter:
        lines.reverse()
        y = 0
        for row in lines[1:]: # ignora primeira linha, vazia (era a última linha)
            x = 0
            for col in row:
                if col == '=':
                    data['walls'].add((x,y))
                elif col == 'x':
                    data['apples'].append((x,y))
                elif col == '@':
                    data['heads'].append((x,y))
                elif col == 'o':
                    data['body'].add((x,y))
                if col != " ":
                    x += 1
            y += 1
        data['dim'] = ((len(lines[-1])+1)//2,len(lines)-1)
        return data
    
    directions = {"E":(-1, 0), "D":(+1, 0), "C":(0, +1), "B":(0, -1)}  # ortogonals
    
    def __init__(self, MundoInicial=grelha, esforco_max=3, plug_in_function=None):
        initialStatus = self.process_txt(MundoInicial) # process txt and convert to a dictionary
        self.initial=EstadoLagarta()
        self.initial['heads']=initialStatus['heads']
        self.initial['body']=initialStatus['body']
        self.initial['efforts'] = [0] * len(self.initial['heads'])
        self.goal = set(initialStatus['apples']) # goal is the set of apple positions
        self.walls = initialStatus['walls'] # walls positions
        self.dim = initialStatus['dim'] # maze dimension (do not need to be squared)
        self.emax = esforco_max
        self.alcancaveis = {} #self.csp_find_alcancaveis()
        self.csp_function = plug_in_function

    
    def actions (self, state):
        h = state['heads'] # heads positions
        b = state['body'] # body
        e = state['efforts'] # efforts
        action_list = []
        if self.csp_function != None and self.csp_function(h,self.alcancaveis) == None:
            return []
        else:
        
            for i, head in enumerate(h):
                x,y = head
                effort = e[i]  # get the effort of this lagarta
            
                # if lagarta has an empty space below the head, the only possible action is down:
                below_pos = (x,y-1)
                if below_pos not in self.walls and below_pos not in b and below_pos not in h:
                    action_list.append((i,'B')) # esta lagarta só pode ir para baixo
                    continue
        
                # lagarta can go up if above cell is free and current effort is < max effort: 
                new_pos = (x+self.directions['C'][0],y+self.directions['C'][1])
                if new_pos not in self.walls and new_pos not in b and new_pos not in h and effort < self.emax:
                    action_list.append((i,'C'))
        
                # going left is possible if:
                # - left cell is free and supported (below there is wall or body)
                #   or
                # - left cell is free and unsupported and lagarta is not in effort
                new_pos = (x+self.directions['E'][0],y+self.directions['E'][1])
                if new_pos not in self.walls and new_pos not in b and new_pos not in h:
                    if effort == 0:
                        action_list.append((i,'E'))
                    else:
                        below_pos = (new_pos[0],new_pos[1]-1)
                        if below_pos in self.walls or below_pos in b or below_pos in h:
                            action_list.append((i,'E'))
        
                # going right is possible if:
                # (same thing, but right)
                new_pos = (x+self.directions['D'][0],y+self.directions['D'][1])
                if new_pos not in self.walls and new_pos not in b and new_pos not in h:
                    if effort == 0:
                        action_list.append((i,'D'))
                    else:
                        below_pos = (new_pos[0],new_pos[1]-1)
                        if below_pos in self.walls or below_pos in b or below_pos in h:
                            action_list.append((i,'D'))    
            return action_list # agora não ordenamos as ações

    
    def result (self, state, action):
        clone=copy.deepcopy(state)
        i,a = action # i identifica a lagarta, segundo a atribuição inicial que nunca muda
        h = clone['heads']
        b = clone['body']
        e = clone['efforts']
        # determine new position of head:
        x,y = h[i]
        new_pos = (x+self.directions[a][0], y+self.directions[a][1])
        clone['heads'][i] = new_pos
        # determine whether effort is increased:
        if a == 'C':
            clone['efforts'][i] += 1
        # determine whether effort goes back to 0:
        if (new_pos[0],new_pos[1]-1) in self.walls or (new_pos[0],new_pos[1]-1) in b or (new_pos[0],new_pos[1]-1) in h:
            clone['efforts'][i] = 0
        # body fills previous head position (we do not worry about the order here, body is a set of positions):
        clone['body'].add((x,y))
        return clone
    
    def goal_test(self, state):
        return set(state['heads']) == self.goal
        # atingimos o objetivo se as posições das cabeças são as mesmas que as posições das maçãs        

    def path_cost(self, c, state1, action, state2):
        i,a = action
        if a == 'C':
            cost_action = 3
        elif a == 'B':
            cost_action = 1
        else:
            cost_action = 2
        return c + cost_action
    
    def display (self, state):
        """Devolve a grelha em modo txt"""
        output = ""
        for y in range(self.dim[1]-1,-1,-1):
        # atenção, invertemos aqui a ordem dos y, pois para display começamos por cima    
            for x in range(self.dim[0]):
                if (x,y) in state['heads']:
                    ch = "@"
                elif (x,y) in self.goal:
                    ch = "x"
                elif (x,y) in self.walls:
                    ch = "="
                elif (x,y) in state['body']:
                    ch = "o"
                else:
                    ch = "."
                output += ch + " "
            output += "\n"
        return output

    
    def executa(self, state, actions_list, verbose=False):
        """Executa uma sequência de acções a partir do estado devolvendo o triplo formado pelo estado, 
        pelo custo acumulado e pelo booleano que indica se o objectivo foi ou não atingido. Se o objectivo 
        for atingido antes da sequência ser atingida, devolve-se o estado e o custo corrente.
        Há o modo verboso e o não verboso, por defeito."""
        cost = 0
        for a in actions_list:
            seg = self.result(state,a)
            cost = self.path_cost(cost,state,a,seg)
            state = seg
            obj = self.goal_test(state)
            if verbose:
                print('Ação:', a)
                print(self.display(state),end='')
                print('Custo Total:',cost)
                print('Esforço:',state['efforts'])
                print('Atingido o objectivo?', obj)
                print()
            if obj:
                break
        return (state, cost, obj)

    def h_dist(self, node):
        """ """
        clone=copy.deepcopy(node.state)
        ## Satisfaz objectivo?
        if self.goal_test(clone):
            return 0
        distancias_lagartas_macas = 0
        for h, g in product(clone['heads'], self.goal):
            distancias_lagartas_macas += manhattan(h,g)
        return distancias_lagartas_macas

    def h_dist_costs(self, node):
        """ """
        clone=copy.deepcopy(node.state)
        ## Satisfaz objectivo?
        if self.goal_test(clone):
            return 0
        sum_distancias_lagartas_macas = 0
        for h, g in product(clone['heads'], self.goal):
            # distância na VERTICAL:
            # se lagarta está acima da maçã, é a distância simples
            # (porque custo é 1 para descer)
            if h[1] > g[1]:
                sum_distancias_lagartas_macas += abs(h[1]-g[1])
            # se lagarta está abaixo da maçã, triplica a distância vertical
            # (porque custo é 3 para subir)
            elif h[1] < g[1]:
                sum_distancias_lagartas_macas += 3*abs(h[1]-g[1])
            # distância na HORIZONTAL:
            # (custo é 2 para direita ou esquerda)
            sum_distancias_lagartas_macas += 2*abs(h[0]-g[0])
        return sum_distancias_lagartas_macas
