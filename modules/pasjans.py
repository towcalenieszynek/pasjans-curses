import pickle
import random
import copy
from collections import deque
import os # Dodano import modułu os
import time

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
        
        # double-click hint functionality
        self.last_hint_time = 0
        self.last_hint_move = None
        self.hint_double_click_window = 1.5  # seconds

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
                    card.hinted = False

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
            # Wyczyść podpowiedzi po cofnięciu ruchu
            self.clear_hints()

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
            # Wyczyść podpowiedzi po wykonaniu ruchu
            self.clear_hints()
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

    def clear_hints(self):
        """Usuwa wszystkie podpowiedzi z kart"""
        for stack in self.game_stacks:
            for card in list(stack.cards):
                card.hinted = False
        if self.reserve_stack.last():
            self.reserve_stack.last().hinted = False
        for stack in self.main_stacks:
            for card in list(stack.cards):
                card.hinted = False
        
        # Reset hint tracking when hints are cleared by cursor movement
        self.last_hint_move = None
        self.last_hint_time = 0

    def find_possible_moves(self):
        """Znajduje możliwe do wykonania ruchy i zwraca listę (źródło, cel)"""
        moves = []
        
        # Sprawdź ruchy z reserve stacka
        if not self.reserve_stack.empty():
            reserve_card = self.reserve_stack.last()
            if not reserve_card.covered:
                # Do main stacków
                for main_stack in self.main_stacks:
                    if main_stack.empty():
                        if reserve_card.figure == 'A':
                            moves.append(('reserve', 0, 'main', self.main_stacks.index(main_stack)))
                    else:
                        # Sprawdź czy karta pasuje do main stacka
                        top_card = main_stack.cards[0]
                        if (top_card.icon == reserve_card.icon and 
                            top_card.figure != 'K' and
                            Figures.all.index(top_card.figure) + 1 == Figures.all.index(reserve_card.figure)):
                            moves.append(('reserve', 0, 'main', self.main_stacks.index(main_stack)))
                
                # Do game stacków
                for i, game_stack in enumerate(self.game_stacks):
                    if game_stack.empty():
                        if reserve_card.figure == 'K':
                            moves.append(('reserve', 0, 'game', i))
                    else:
                        # Sprawdź czy karta pasuje do game stacka
                        top_card = game_stack.last()
                        if (not top_card.covered and
                            top_card.color != reserve_card.color and
                            top_card.figure != 'A' and
                            Figures.all.index(top_card.figure) - 1 == Figures.all.index(reserve_card.figure)):
                            moves.append(('reserve', 0, 'game', i))
        
        # Sprawdź ruchy z game stacków
        for i, source_stack in enumerate(self.game_stacks):
            if not source_stack.empty():
                # Znajdź pierwszą odkrytą kartę
                for j, card in enumerate(list(source_stack.cards)):
                    if not card.covered:
                        # Do main stacków
                        for main_stack in self.main_stacks:
                            if main_stack.empty():
                                if card.figure == 'A':
                                    moves.append(('game', i, 'main', self.main_stacks.index(main_stack), j))
                            else:
                                # Sprawdź czy karta pasuje do main stacka
                                top_card = main_stack.cards[0]
                                if (top_card.icon == card.icon and 
                                    top_card.figure != 'K' and
                                    Figures.all.index(top_card.figure) + 1 == Figures.all.index(card.figure)):
                                    moves.append(('game', i, 'main', self.main_stacks.index(main_stack), j))
                        
                        # Do innych game stacków (tylko ostatnią kartę)
                        if j == len(source_stack.cards) - 1:  # Tylko ostatnia karta
                            for k, target_stack in enumerate(self.game_stacks):
                                if k != i:  # Nie do tego samego stacka
                                    if target_stack.empty():
                                        if card.figure == 'K':
                                            moves.append(('game', i, 'game', k, j))
                                    else:
                                        # Sprawdź czy karta pasuje do game stacka
                                        top_card = target_stack.last()
                                        if (not top_card.covered and
                                            top_card.color != card.color and
                                            top_card.figure != 'A' and
                                            Figures.all.index(top_card.figure) - 1 == Figures.all.index(card.figure)):
                                            moves.append(('game', i, 'game', k, j))
                        break  # Sprawdź tylko pierwszą odkrytą kartę
        
        return moves

    def execute_hinted_move(self, move):
        """Automatycznie wykonuje podpowiedziany ruch"""
        if not move:
            return False
            
        initial_steps = self.steps
        
        try:
            if move[0] == 'reserve':
                # Ruch z reserve stacka
                source_stack = self.reserve_stack
                if move[2] == 'main':
                    target_stack = self.main_stacks[move[3]]
                elif move[2] == 'game':
                    target_stack = self.game_stacks[move[3]]
                else:
                    return False
                    
                # Wykonaj ruch (ostatnia karta z reserve stacka)
                self.move(source_stack, 0, target_stack)
                
            elif move[0] == 'game':
                # Ruch z game stacka
                source_stack_idx = move[1]
                source_stack = self.game_stacks[source_stack_idx]
                card_idx = move[4] if len(move) > 4 else len(source_stack.cards) - 1
                
                if move[2] == 'main':
                    target_stack = self.main_stacks[move[3]]
                elif move[2] == 'game':
                    target_stack = self.game_stacks[move[3]]
                else:
                    return False
                    
                # Wykonaj ruch
                self.move(source_stack, card_idx, target_stack)
                
        except (IndexError, AttributeError):
            return False
            
        # Sprawdź czy ruch się udał przez porównanie liczby kroków
        return self.steps > initial_steps

    def show_hint(self):
        """Wyświetla podpowiedź - podświetla pierwszą możliwą kartę do ruchu lub wykonuje ruch przy double-click"""
        current_time = time.time()
        
        # Sprawdź czy to double-click H
        if (current_time - self.last_hint_time <= self.hint_double_click_window and 
            self.last_hint_move is not None):
            
            # Sprawdź czy ostatni ruch jest nadal możliwy
            current_moves = self.find_possible_moves()
            if current_moves and self.last_hint_move in current_moves:
                # Zachowaj ruch przed wyczyszczeniem podpowiedzi
                move_to_execute = self.last_hint_move
                
                # Wyczyść podpowiedzi wizualne (ale nie resetuj last_hint_move jeszcze)
                for stack in self.game_stacks:
                    for card in list(stack.cards):
                        card.hinted = False
                if self.reserve_stack.last():
                    self.reserve_stack.last().hinted = False
                for stack in self.main_stacks:
                    for card in list(stack.cards):
                        card.hinted = False
                
                # Wykonaj ruch automatycznie
                if self.execute_hinted_move(move_to_execute):
                    self.set_notification('Podpowiedź: Ruch wykonany automatycznie!', 2)
                    self.last_hint_move = None
                    self.last_hint_time = 0
                    return
                else:
                    self.set_notification('Nie można wykonać ruchu automatycznie', 2)
            
            # Jeśli ruch nie jest możliwy, pokaż nową podpowiedź
            self.last_hint_move = None
        
        # Normalna podpowiedź lub gdy double-click nie zadziałał
        self.clear_hints()
        moves = self.find_possible_moves()
        
        if moves:
            # Wybierz pierwszy dostępny ruch
            move = moves[0]
            self.last_hint_move = move
            self.last_hint_time = current_time
            
            if move[0] == 'reserve':
                # Podświetl kartę z reserve stacka
                if not self.reserve_stack.empty():
                    self.reserve_stack.last().hinted = True
                    if move[2] == 'main':
                        # Ruch do main stacka
                        target_stack_idx = move[3]
                        self.set_notification(f'Podpowiedź: Przenieś kartę z stosu rezerwowego na główny stos {target_stack_idx + 1}', 3)
                    elif move[2] == 'game':
                        # Ruch do game stacka
                        target_stack_idx = move[3]
                        self.set_notification(f'Podpowiedź: Przenieś kartę z stosu rezerwowego na stos gry {target_stack_idx + 1}', 3)
            elif move[0] == 'game':
                # Podświetl kartę z game stacka
                source_stack_idx = move[1]
                card_idx = move[4] if len(move) > 4 else len(self.game_stacks[source_stack_idx].cards) - 1
                if card_idx < len(self.game_stacks[source_stack_idx].cards):
                    self.game_stacks[source_stack_idx].cards[card_idx].hinted = True
                    if move[2] == 'main':
                        # Ruch do main stacka
                        target_stack_idx = move[3]
                        self.set_notification(f'Podpowiedź: Przenieś kartę ze stosu gry {source_stack_idx + 1} na główny stos {target_stack_idx + 1}', 3)
                    elif move[2] == 'game':
                        # Ruch do innego game stacka
                        target_stack_idx = move[3]
                        self.set_notification(f'Podpowiedź: Przenieś kartę ze stosu gry {source_stack_idx + 1} na stos gry {target_stack_idx + 1}', 3)
        else:
            self.set_notification('Brak dostępnych ruchów. Spróbuj dobrać kartę ze stosu rezerwowego.', 3)
            self.last_hint_move = None
            self.last_hint_time = 0
