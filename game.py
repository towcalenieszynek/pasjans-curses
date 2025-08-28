#--- SKRYPT STARTOWY GRY PASJANS ---
# publikacja na git

import curses

from modules.gamestate import GameState
from modules.pasjans import Pasjans
from modules.renderer import Renderer
from modules.ranking import Ranking, RankingRecord

class GameUIManager:
    def __init__(self, pasjans, renderer):
        self.pasjans = pasjans
        self.renderer = renderer
        self.game_state = GameState.MAIN_MENU
        self.selected_col = 0
        self.selected_row = 0
        self.in_reserve_stack = False
        self.in_main_stacks = False
        self.selecting = False
        self.source = () # just in case

        self.main_menu_options = ['rozpocznij grę', 'poziom łatwy', 'poziom trudny', 'wyświetl ranking', 'wczytaj grę (również klawiszem L)']
        self.menu_pointer = 1
        self.ranking_sort_by_difficulty_level = False
        self.reset_ranking_confirmation = False

        self.game_over_pointer = 0

        self.nick = ''
        pass
    
    def get_cursor_info(self):
        #funkcja zwraca informacje o kursorze, ktore sa potrzebne klasie Renderer
        cursor = {
            'selected_col': self.selected_col,
            'selected_row': self.selected_row,
            'in_reserve_stack': self.in_reserve_stack,
            'in_main_stacks': self.in_main_stacks,
            'selecting': self.selecting
        }
        return cursor
    
    def handle_game_input(self, key, state):
        # funkcja obsluguje inputy w trakcie gry, ktore sa zwracane prez Renderer
            game_state = state
            stack = game_state['game_stacks'][self.selected_col]

            if key == ord('a'):
                if not self.in_reserve_stack:
                    if self.in_main_stacks:
                        self.selected_col = (self.selected_col - 1) % len(game_state['main_stacks'])
                    else:
                        self.selected_col = (self.selected_col - 1) % len(game_state['game_stacks'])
                        self.set_game_row()
                # Clear hints when user moves cursor
                self.pasjans.clear_hints()



            elif key == ord('d'):
                if not self.in_reserve_stack:
                    if self.in_main_stacks:
                        self.selected_col = (self.selected_col + 1) % len(game_state['main_stacks'])
                    else:
                        self.selected_col = (self.selected_col + 1) % len(game_state['game_stacks'])
                        self.set_game_row()
                # Clear hints when user moves cursor
                self.pasjans.clear_hints()


            elif key == ord('w'):
                if self.in_main_stacks:
                    self.in_main_stacks = False
                    stack = game_state['game_stacks'][self.selected_col]
                    self.selected_row = len(stack.cards) - 1 if stack.cards else 0
                else:
                    if self.selected_row == 0:
                        self.in_reserve_stack = True
                    else:
                        self.selected_row = max(0, self.selected_row - 1)
                # Clear hints when user moves cursor
                self.pasjans.clear_hints()


            elif key == ord('s'):
                if not self.in_main_stacks:
                    if not self.in_reserve_stack:
                        stack = game_state['game_stacks'][self.selected_col]
                        if self.selected_row >= len(stack.cards) - 1 or len(stack.cards) == 0:
                            self.in_main_stacks = True
                            self.selected_col = min(3, self.selected_col)
                            self.selected_row = 0
                        else:
                            self.selected_row = min(len(stack.cards) - 1, self.selected_row + 1)
                    else:
                        self.in_reserve_stack = False
                # Clear hints when user moves cursor
                self.pasjans.clear_hints()

            elif key == 10:  # Enter
                self.toggle_selection()

            elif key == ord('e') and self.in_reserve_stack:
                self.pasjans.reserve_stack.step_over()

            elif key == ord('l') and not self.selecting:
                self.selected_col = 0
                self.selected_row = 0
                self.pasjans.load_save()

            elif key == ord('r') and not self.selecting:
                self.pasjans.rewind(-1)

            elif key == ord('t') and not self.selecting:
                self.pasjans.rewind(1)
            
            elif key == ord('h') and not self.selecting:
                self.pasjans.show_hint()
            
            elif key == ord('q') and not self.selecting:
                self.pasjans.save()
                self.game_state = GameState.MAIN_MENU
                self.self_clean()

    def toggle_selection(self):
        # funkcja obsluguje przesuwanie kart
        # i zaznaczanie ich do przeniesienia
        reserve_stack = self.pasjans.reserve_stack
        game_stacks = self.pasjans.game_stacks
        main_stacks = self.pasjans.main_stacks

        if not self.selecting:
            if self.in_main_stacks:
                return
            elif self.in_reserve_stack:
                if not reserve_stack.empty():
                    card = reserve_stack.last()
                    card.selected = True
                else:
                    return
            else:
                if not game_stacks[self.selected_col].empty():
                    cards = list(game_stacks[self.selected_col].cards)[self.selected_row:]
                    if cards[0].covered:
                        #nie wybieramy zakrytych kart
                        return
                    else:
                        for card in cards:
                            card.selected = True
                else:
                    return
            self.selecting = True
            self.source = (self.selected_col, self.selected_row, self.in_reserve_stack)
        else:
            if self.in_reserve_stack:
                return
            else:
                if self.in_main_stacks:
                    is_empty = main_stacks[self.selected_col].empty()
                    if not is_empty:
                        card = main_stacks[self.selected_col].cards[self.selected_row]
                        is_last_card = (self.selected_row == 0) 
                else:
                    is_empty = game_stacks[self.selected_col].empty()
                    if not is_empty:
                        card = game_stacks[self.selected_col].cards[self.selected_row]
                        is_last_card = (self.selected_row == len(game_stacks[self.selected_col].cards)-1) or game_stacks[self.selected_col].empty()
                if is_empty or (not card.covered and is_last_card):
                    src_col, src_row, from_reserve = self.source
                    dest_col = self.selected_col
                    
                    if from_reserve: # przenosimy z reserve stacka
                        reserve_stack.last().selected = False
                        if self.in_main_stacks:
                            self.pasjans.move(reserve_stack, src_row, main_stacks[dest_col])
                        else:
                            self.pasjans.move(reserve_stack, src_row, game_stacks[dest_col])

                    else: # przenosimy z game stacka
                        if self.in_main_stacks:
                            self.pasjans.move(game_stacks[src_col], src_row, main_stacks[dest_col])
                        else:
                            self.pasjans.move(game_stacks[src_col], src_row, game_stacks[dest_col])

                    self.selecting = False
                    self.clear_selection()

    def clear_selection(self):
        #czysci wszystkie zaznaczenia kart
        for stack in self.pasjans.game_stacks:
            for card in list(stack.cards):
                card.selected = False
        pass

    def set_game_row(self):
        stack = self.pasjans.game_stacks[self.selected_col]
        set_to_last = True # czy ustawiac na ostatnia karte zawsze / czy najwyzsza odkryta
        if set_to_last:
            self.selected_row = len(stack.cards) - 1
        else:
            for i, card in enumerate(stack.cards):
                if not card.covered:
                    self.selected_row = i
                    break

    def self_clean(self):
        self.selected_col = 0
        self.selected_row = 0
        self.in_reserve_stack = False
        self.in_main_stacks = False
        self.selecting = False
        self.source = ()
        pass

    def assign_pasjans_instance(self, pasjans):
        #przypisuje instancje pasjansa do managera
        self.pasjans = pasjans

    def handle_menu_input(self, key):
        # funkcja obsluguje inputy w trakcie menu
        def load_game_from_save():
            self.assign_pasjans_instance(Pasjans('łatwy')) #uzywamy takiej dummy instancji, zeby nic nie crashowalo, funkcja load_save() sama ustawia odpowiedni tryb
            self.pasjans.load_save()
            self.game_state = GameState.PLAYING

        if key == ord('w'):
            if self.menu_pointer == 3:
                self.menu_pointer = 1
            self.menu_pointer = max(1, self.menu_pointer - 1)
            pass
        elif key == ord('s'):
            self.menu_pointer = min(len(self.main_menu_options) -1, self.menu_pointer + 1)
            pass
        elif key == ord('l'):
            load_game_from_save()
            pass
        elif key == 10:
            if self.menu_pointer == 0:
                pass
            elif self.menu_pointer < 3:
                tryb = 'łatwy' if self.main_menu_options[self.menu_pointer] == 'poziom łatwy' else 'trudny'
                self.assign_pasjans_instance(Pasjans(tryb))
                self.game_state = GameState.PLAYING
                pass
            elif self.menu_pointer == 3:
                self.game_state = GameState.RANKING
                self.ranking = Ranking()
                pass
            elif self.menu_pointer == 4:
                load_game_from_save()
                pass

    def handle_ranking_input(self, key):
        # funkcja obsluguje inputy w trakcie rankingu
        #self.reset_ranking_confirmation to dwuetapowe potwierdzenie resetu rankingu
        if key == ord('q'):
            if self.reset_ranking_confirmation:
                self.reset_ranking_confirmation = False    
            self.game_state = GameState.MAIN_MENU
        elif key == ord('e'):
            if self.reset_ranking_confirmation:
                self.reset_ranking_confirmation = False    
            self.ranking_sort_by_difficulty_level = not self.ranking_sort_by_difficulty_level
            pass
        elif key == ord('r'):
            if self.reset_ranking_confirmation:
                if hasattr(self, 'ranking') and self.ranking is not None:
                    self.ranking.reset_ranking()
                self.reset_ranking_confirmation = False
            else:
                self.reset_ranking_confirmation = True
        elif key != None:
            if self.reset_ranking_confirmation:
                self.reset_ranking_confirmation = False    
            pass

    def handle_game_over_input(self, key):
        # funkcja obsluguje inputy w trakcie ekranu konca gry
        if key == None:
            return
        elif key == ord('w'):
            self.game_over_pointer = max(0, self.game_over_pointer - 1)
        elif key == ord('s'):
            self.game_over_pointer = min(1, self.game_over_pointer + 1)
        elif key == 10:
            if self.game_over_pointer == 0:
                self.nick = ''
                self.game_state = GameState.ENTER_NICKNAME
                pass
            elif self.game_over_pointer == 1:
                self.ranking = Ranking()
                self.ranking.add(RankingRecord(self.pasjans.steps, self.pasjans.is_hard_mode, '-'))
                self.game_state = GameState.MAIN_MENU
                pass

    def handle_enter_nickname_input(self, key):
        # funkcja obsluguje inputy w trakcie wpisywania nicku
        if key != None:
            if ord('a') <= key <= ord('z'):
                if len(self.nick) < 5:
                    self.nick += chr(key).upper()
            elif ord('A') <= key <= ord('Z'):
                if len(self.nick) < 5:
                    self.nick += chr(key)
            elif key == curses.KEY_BACKSPACE or key == 127 or key == ord('\b'):
                if len(self.nick) > 0:
                    self.nick = self.nick[:-1]
            elif key == 10:
                self.ranking = Ranking()
                self.ranking.add(RankingRecord(self.pasjans.steps, self.pasjans.is_hard_mode, self.nick if len(self.nick) > 0 else '-'))
                self.game_state = GameState.MAIN_MENU

def main(stdscr):
    # glowna petla gry
    # plik gamestate.py zawiera wszystkie stany gry, ktore są potrzebne do działania różnych elementów gry
    screen = Renderer(stdscr)
    manager = GameUIManager(Pasjans(), screen)

    while True:
        game_state = manager.game_state
        pasjans = manager.pasjans

        if game_state == GameState.PLAYING:
            if pasjans.is_game_won():
                manager.game_state = GameState.ANIMATING_WIN
            else:
                #logika wyswietlania gry
                key = screen.update(pasjans.state(), manager.get_cursor_info(), pasjans.notification)
                pasjans.notification_tick()
                manager.handle_game_input(key, pasjans.state())

        elif game_state == GameState.MAIN_MENU:
            key = screen.main_menu(manager.main_menu_options, manager.menu_pointer)
            manager.handle_menu_input(key)
        
        elif game_state == GameState.ANIMATING_WIN:
            stdscr.nodelay(True)
            pasjans.set_notification('Wygrywasz. Trwa układanie...', 1)
            while pasjans.perform_win_animation_step():
                key = screen.update(pasjans.state(), manager.get_cursor_info(), pasjans.notification)
                curses.napms(120)
            pasjans.notification_tick()

            stdscr.nodelay(False)
            manager.game_state = GameState.GAME_OVER_WON

        elif game_state == GameState.RANKING:
            condition = manager.ranking_sort_by_difficulty_level
            key = screen.ranking(manager.ranking.view(condition), condition, manager.reset_ranking_confirmation)
            manager.handle_ranking_input(key)

        elif game_state == GameState.GAME_OVER_WON:
            key = screen.game_over_won(pasjans.steps, pasjans.is_hard_mode, manager.game_over_pointer)
            manager.handle_game_over_input(key)

        elif game_state == GameState.ENTER_NICKNAME:
            stdscr.nodelay(False)
            key = screen.enter_nickname(manager.nick)
            manager.handle_enter_nickname_input(key)

curses.wrapper(main)

