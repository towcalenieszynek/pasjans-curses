class State:
    def __init__(self, game_stacks, reserve_stack, main_stacks, steps, is_hard_mode):
        self.main_stacks = main_stacks
        self.game_stacks = game_stacks
        self.reserve_stack = reserve_stack
        self.steps = steps
        self.is_hard_mode = is_hard_mode
        pass
    def unpack(self):
        return(self.game_stacks, self.reserve_stack, self.main_stacks, self.steps, self.is_hard_mode)
    
class Snapshot:
    def __init__(self, history, current_state):
        self.history = history # deque o max len = 3 przechowujaca 3 obiekty typu State
        self.current_state = current_state # obiekt typu State
    def unpack(self):
        return (self.history, self.current_state)