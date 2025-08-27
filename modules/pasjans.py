import pickle
import random
import copy
from collections import deque
import os # Dodano import modułu os

from modules.card import *
from modules.stack import Stack
from modules.state import Snapshot, State


class Pasjans:
    def __init__(self, tryb='łatwy'):
        self.is_hard_mode = True if tryb == 'trudny' else False
        self.history = deque(maxlen=3)
        self.notification = ''
        self.ticks = 0
        self.steps = 0

        # zarzadzanie historia
        self.history_Browse = None
        self.history_pointer = 2 # ostatni element

        self.create_deck()
        self.create_stacks()

        self.current_state = self.state(True)
    
    def debug(self):
        cards = []
        for figure in Figures.all[:7]:
            card = Card(figure, Icon.PIK)
            card.covered = False
            cards.append(card)
            pass

        for i, stack in enumerate(self.game_stacks):
            stack.cards = deque([])
            card = cards[i]
            stack.cards.append(card)

    def create_deck(self):
        colors = [CardInfo.Icon.KARO, CardInfo.Icon.KIER, CardInfo.Icon.PIK, CardInfo.Icon.TREFL]
        self.deck = []
        for figure in CardInfo.Figures.all:
            for color in colors:
                self.deck.append(Card(figure, color))

    def create_stacks(self):
        self.game_stacks = []
        random.shuffle(self.deck)
        for i in range(7):
            self.game_stacks.append(Stack(self.deck[:(i+1)], 'game'))
            self.deck = self.deck[(i+1):]
        self.reserve_stack = Stack(self.deck, 'reserve', True if self.is_hard_mode else False)
        self.main_stacks = []
        for _ in range(4):
            self.main_stacks.append(Stack([], 'main'))

    def is_game_won(self):
        if not self.reserve_stack.empty():
            return False
        for stack in self.game_stacks:
            for card in list(stack.cards):
                if card.covered:
                    return False 
        return True

    def state(self, state_obj=None):
        if state_obj:
            game_stacks_copy = copy.deepcopy(self.game_stacks)
            # wczytywane stany są zapisywane jeszcze w momencie kiedy karty mają atrybut selectedt 
            # do historii zapisujmy stany kart bez tych atrybutów
            for stack in game_stacks_copy:
                for card in list(stack.cards):
                    card.selected = False

            state = State(
                game_stacks_copy,
                copy.deepcopy(self.reserve_stack),
                copy.deepcopy(self.main_stacks),
                copy.deepcopy(self.steps),
                copy.deepcopy(self.is_hard_mode)
            )
        else:
            state = {
                'game_stacks': self.game_stacks,
                'reserve_stack': self.reserve_stack,
                'main_stacks': self.main_stacks,
                'is_hard_mode': self.is_hard_mode
            }
        return state
    
    def rewind(self, direction):
        if len(self.history) > 0:
            self.history_Browse = True
            self.history_pointer = min(len(self.history)-1, (self.history_pointer + direction) % 3)
            self.load_state(self.history[self.history_pointer])
            self.set_notification('Cofnięto o jeden ruch w {}'.format('prawo.' if direction > 0 else 'lewo.'), 1)

    def move(self, from_stack, from_pos, target_stack):
        state = self.state(True)
        if from_stack.move(target_stack, from_pos):
            # jezeli cofamy jakis ruch to ruchy wykonane po tym ruchu nie moga istniec, dlatego na wszelki kasujemy historię
            if self.history_Browse:
                self.history.clear()
                self.history_Browse = False
            self.steps += 1
            self.history.append(state)
            self.current_state = self.state(True)
            self.save()
        pass

    def save(self, file="save.pkl"):
        save_directory = "save"
        full_path = os.path.join(save_directory, file)
        try:
            os.makedirs(save_directory, exist_ok=True)
            with open(full_path, 'wb') as f:
                pickle.dump(Snapshot(self.history, self.current_state), f)
            return True
        except Exception as e: #logowanie błędu
            self.set_notification("Błąd podczas zapisywania pliku: {}".format(str(e)), 1)
            return False
        
    def load_save(self, file="save.pkl"):
        save_directory = "save"
        full_path = os.path.join(save_directory, file)
        try:
            with open(full_path, 'rb') as f:
                snapshot = pickle.load(f)
                self.history, self.current_state = snapshot.unpack()
                self.load_state(self.current_state)
                self.set_notification('Gra została wczytana.', 1)
                return True
        except Exception as e: #logowanie błędu
            self.set_notification("Błąd podczas wczytywania pliku: {}".format(str(e)), 1)
            return False
        
    def load_state(self, state):
        # zmienna state to obiekt klasy State
        self.game_stacks, self.reserve_stack, self.main_stacks, self.steps, self.is_hard_mode = state.unpack()

    def set_notification(self, notification, ticks):
        self.notification = str(notification)
        self.ticks = ticks-1

    def notification_tick(self):
        self.ticks -= 1
        if self.ticks < 0:
            self.ticks = 0
            self.notification = ''

    def stacks_empty(self):
        for stack in self.game_stacks:
            if not stack.empty():
                return False
        return True

    def match_main_stack_to_icon(self, icon):
        for stack in self.main_stacks:
            if stack.contained_icon == icon:
                return stack
            
        for stack in self.main_stacks:
            if stack.contained_icon == None:
                return stack
        return None

    def perform_win_animation_step(self):
        for stack in self.game_stacks:
            card_to_move = stack.last()
            if card_to_move: 
                target_stack = self.match_main_stack_to_icon(card_to_move.icon)
                if target_stack:
                    if target_stack.add(card_to_move):
                        stack.cards.pop()
                        return True 
        return False # nie wykonano ruchu
