from searchPlus import *

# predefinição de um mundo inicial simples:
line1 = "= = = = = = =\n"
line2 = "= x . . . . =\n"
line3 = "= . . . = . =\n"
line4 = "= . . . = . =\n"
line5 = "= = = . = . =\n"
line6 = "= @ . . . . =\n"
line7 = "= = = = = = =\n"
grid = line1 + line2 + line3 + line4 + line5 + line6 + line7

class MundoLagarta(Problem):

    def __init__(self, mundo=grid):
        lines = mundo.strip().split("\n")
        self.map = [line.split() for line in (lines)]  
        self.head = None
        self.goal = None 
        self.body = set()
        self.walls = set()
        board = mundo.strip().split("\n")
        for i, line in enumerate(reversed(board)):
            for j, char in enumerate(line.split()):
                if char == "@" :
                    self.head= (j,i)
                if char == "x" :
                    self.goal = (j,i)
                if char == "=" : 
                    self.walls.add((j,i))
                if char == "o" : 
                    self.body.add((j,i))
                    
                    
        self.initial = (self.head,self.body,0)
                    
            
    def actions (self, state):
        head, body, effort = state
        moves = []
        x, y = head
        if (x,y-1) not in self.walls and (x,y-1) not in body :
            return ["B"]
        if effort != 3 and (x,y+1) not in self.walls and (x,y+1) not in body :
            moves.append("C")
        if (x+1,y) not in self.walls and  (x+1,y) not in body:
            if effort == 0 or (x+1,y-1) in self.walls or (x+1,y-1) in body :
                moves.append("D")
        if (x-1,y) not in self.walls and (x-1,y) not in body:
            if effort == 0 or (x-1,y-1) in self.walls or (x-1,y-1) in body :
                moves.append("E")
            
        return moves
            
        

    def result (self, state, action):
        head, body, effort = state
        x, y = head
        new_body = set(body)
        new_body.add((x,y)) 
        if action == "B" :
            new_head = (x,y-1)
        if action == "C" :
            new_head = (x,y+1)
        if action == "D" :
            new_head = (x+1,y)
        if action == "E" :
            new_head = (x-1,y)
            
        if action == "C" :
            new_effort = effort +1
        else:
            xn, yn = new_head
            if (xn,yn-1) in self.walls or (xn,yn-1) in new_body:
                new_effort = 0
            else:
                new_effort = effort
        
        return (new_head, new_body, new_effort)
        

    def goal_test (self, state):
        head, body, effort = state
        return head == self.goal

    def display (self, state):
        head, body, effort= state
        n_rows = len(self.map)
        board_copy = [row[:] for row in self.map]
        for (x,y)in body:
            board_copy[n_rows - 1 - y][x] = "o" 
             
        x, y = head 
        board_copy[n_rows - 1 - y][x] = "@"
        display = ""
        for row in board_copy:
            display += " ".join(row) + "\n"
               
        return display
            

    def executa(self, state, actions_list, verbose=False):
        """Executa uma sequência de ações a partir do estado, devolvendo o triplo formado pelo estado 
        final, o custo acumulado e o booleano que indica se o objectivo foi ou não atingido. Se o
        objectivo for atingido antes da sequência ser toda executada, devolve-se o estado e o custo
        corrente. Há o modo verboso e o não verboso, este último selecionado por defeito."""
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
                print('Atingido o objetivo?', obj)
                print()
            if obj:
                break
        return (state, cost, obj)