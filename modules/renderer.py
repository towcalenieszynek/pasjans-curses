import curses

# from modules.pasjans import Pasjans
# from modules.state import State
# from collections import deque

class Renderer:
    def __init__(self, stdscr):
        self.game_stacks = []
        self.reserve_stack = []
        self.main_stacks = []
        # wskazniki wybranej karty
        self.selected_col = 0
        self.selected_row = 0
        # czy zaznaczamy karte
        self.selecting = False
        # konieczne do rozroznienia czy jestesmy w reserve stacku czy w main stacks
        self.in_main_stacks = False
        self.in_reserve_stack = False
        self.stdscr = stdscr
        self.empty_card = '***'
        # self.source = ()

        curses.curs_set(0)
        curses.start_color()
        curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK) #kolor kart Karo i Kier
        curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK) #kolor kart Trefl i Pik
        curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK) #kolor podstawowy
        curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK) #kolor zaznaczenia
        curses.init_pair(5, curses.COLOR_GREEN, curses.COLOR_BLACK) #kolor podpowiedzi
        self.def_color = curses.color_pair(3)

        pass
    
    def scroutput(self, y, x, string, color_pair=None):
        # funkcja do wyswietlania stringa na ekranie, zapobiegajaca crashom ze wzgledu na przekroczenie granic ekranu
        # dodatkowo przyjmuje opcjonalny argument color_pair, ktory jest domyslnie ustawiony na self.def_color, czyli bialy tekst
        if type(color_pair) == type(None):
            color_pair = self.def_color
        else:
            pass
        
        try:
            return self.stdscr.addstr(y, x, string, color_pair)
        except:
            pass

    def center_string(self, string, leng, y):
        # funkcja do centrowania stringa na ekranie wzgledem jakiegos stringa, ktorego dlugosc znamy i jest to leng
        self.scroutput(y, int((leng - len(string))/ 2), string)

    def update(self, state, cursor, napis = ''):
        # funkcja do aktualizacji ekranu, przyjmuje stan gry i kursor
        self.stdscr.clear()

        SPACING_BETWEEN_GAME_STACKS = 13

        # rozpakowanie stanu gry
        self.game_stacks = state['game_stacks']
        self.reserve_stack = state['reserve_stack']
        self.main_stacks = state['main_stacks']
        self.is_hard_mode = state['is_hard_mode']
        
        # rozpakowanie kursora
        self.selected_col = cursor['selected_col']
        self.selected_row = cursor['selected_row']
        self.in_reserve_stack = cursor['in_reserve_stack']
        self.in_main_stacks = cursor['in_main_stacks']
        self.selecting = cursor['selecting']

        self.scroutput(0, 0, "Reserve Stack")
        if self.reserve_stack.length() > 12:
            string = '[XX][XX]'
        else:
            string = '[XX]'

        # wyswietlanie reserve stacka
        if self.is_hard_mode:
            cards = list(self.reserve_stack.cards)[-3:]
            if len(cards) == 0:
                self.scroutput(0, 14, '[{}]'.format(self.empty_card), self.def_color)
            else:
                x = 0
                self.scroutput(0, 14, string)
                x += len(string)

                if len(cards) > 1:
                    for card in cards[:-1]:
                        self.scroutput(0, 14 + x, str(card), curses.color_pair(card.ui_color()))
                        x += len(str(card))

                card = cards[-1] # bierzemy last karte
                color = 4 if self.in_reserve_stack else (5 if card.hinted else card.ui_color())
                self.scroutput(0, 14+x, str(card), curses.color_pair(color))
                x += 5
                
                checkbox = '[x]' if self.reserve_stack.last().selected else ''
                self.scroutput(0, 14+x, checkbox)

        else:
            card = self.reserve_stack.last()
            if card != None:
                self.scroutput(0, 14, string)
                color = 4 if self.in_reserve_stack else (5 if card.hinted else card.ui_color())
                self.scroutput(0, 14+len(string), str(card), curses.color_pair(color))
                checkbox = '[x]' if self.reserve_stack.last().selected else ''
                self.scroutput(0, 14+len(string)+5, checkbox)
            else:
                self.scroutput(0, 14, '[{}]'.format(self.empty_card), self.def_color)

        # wyswietlanie game stackow
        game_stacks_lengths = []
        for i, stack in enumerate(self.game_stacks):
            st_pos = i*SPACING_BETWEEN_GAME_STACKS
            self.scroutput(2, st_pos, '{} Stack'.format(i+1))
            if not stack.empty():
                for j, card in enumerate(list(stack.cards)):
                    y = j+3
                    x = st_pos + 2
                    highlighted = (i == self.selected_col and j == self.selected_row and not self.in_main_stacks and not self.in_reserve_stack)
                    color = 4 if highlighted else (5 if card.hinted else card.ui_color())
                    self.scroutput(y, x, str(card), curses.color_pair(color))
                    checkbox = '[x]' if card.selected else ''
                    self.scroutput(y, x + 5, checkbox)
            else:
                y = 3
                x = st_pos + 2
                highlighted = (i == self.selected_col and not self.in_main_stacks and not self.in_reserve_stack)
                if highlighted:
                    self.scroutput(y, x, self.empty_card, curses.color_pair(4))
                else:
                    self.scroutput(y, x, self.empty_card)
            game_stacks_lengths.append(len(stack.cards))

        #dynamic positiong na osi y kiedy stack sie wydluza

        st_y = 12
        if max(game_stacks_lengths) > 6:
            st_y += max(game_stacks_lengths) - 6

        y_offset_for_desc = -1
        self.center_string('---- Main Stacks ----', 7*13 + 7, st_y)

        # wyswietlanie main stackow
        for i, stack in enumerate(self.main_stacks):
            st_x = i * 9
            self.scroutput(st_y + 2, st_x, f'{i + 1} Stack')
            highlighted = (i == self.selected_col and self.in_main_stacks)
            if not stack.empty():
                for j, card in enumerate(list(stack.cards)[:6]): 
                    y = j + st_y + 3
                    x = st_x + 2
                    color = 4 if highlighted else (5 if card.hinted else card.ui_color())
                    self.scroutput(y, x, str(card), curses.color_pair(color))
                    if j == len(stack.cards) - 1:
                        checkbox = '[x]' if card.selected else ''
                        self.scroutput(y, x + 5, checkbox)
            else:
                y = st_y + 3
                x = st_x + 2
                if highlighted:
                    self.scroutput(y, x, self.empty_card, curses.color_pair(4))
                else:
                    self.scroutput(y, x, self.empty_card)
            y_offset_for_desc = max(y, y_offset_for_desc) # zeby nie bylo, ze sie nakladaja opisy stackow
        
        st_y = y_offset_for_desc + 3
        first_column = 'W/A/S/D - poruszanie się po stosach    Enter - wybór   E - dobierz kartę (kiedy na stosie rezerwowym)   H - podpowiedź'
        self.center_string(napis, len(first_column), st_y) # napis - to gra.notification

        st_y += 2
        # wyswietlanie sterowania
        self.center_string('=== Sterowanie ===', len(first_column), st_y)
        st_y += 1
        self.scroutput(st_y, 0, first_column)
        st_y += 1
        self.center_string('R/T - nawigacja po historii    L - wczytaj grę   Q - wyjdź do menu', len(first_column), st_y)

        choice = self.stdscr.getch()
        return choice
    

    def main_menu(self, options, menu_pointer):
        title = r"""
  _____          _                 
 |  __ \        (_)                
 | |__) |_ _ ___ _  __ _ _ __  ___ 
 |  ___/ _` / __| |/ _` | '_ \/ __|
 | |  | (_| \__ \ | (_| | | | \__ \
 |_|   \__,_|___/ |\__,_|_| |_|___/
               _/ |                
              |__/                 
"""
        self.stdscr.clear()
        y_offset = 0
        self.scroutput(y_offset, 5, title)
        y_offset += 10 # wysokosc tytulu ASCII
        self.scroutput(y_offset, 0, 'Wybierz opcję (użyj klawiszy W oraz S):')
        for i, option in enumerate(options):
            if menu_pointer > 2:
                if i == 1:
                    continue
                elif i == 2:
                    continue
            y_offset += 1
            color = curses.color_pair(4) if i == menu_pointer else self.def_color
            if i == 1 or i == 2:
                napis = ('  > ' + option) if (i == menu_pointer) else ' ' + option
            else:
                napis = ('> ' + option) if (i == menu_pointer) else option
            self.scroutput(y_offset, 0, napis, color)

        choice = self.stdscr.getch()
        return choice

    def ranking(self, leaderboard, sort_condition, confirmation):
        title = r"""
  _____             _    _             
 |  __ \           | |  (_)            
 | |__) |__ _ _ __ | | ___ _ __   __ _ 
 |  _  // _` | '_ \| |/ / | '_ \ / _` |
 | | \ \ (_| | | | |   <| | | | | (_| |
 |_|  \_\__,_|_| |_|_|\_\_|_| |_|\__, |
                                  __/ |
                                 |___/ 
"""
        self.stdscr.clear()
        self.scroutput(0, 0, title)
        y_offset = 10 # wysokosc tytulu ASCII
        self.scroutput(y_offset, 4, '(sortowanie po {})'.format('liczbie kroków' if not sort_condition else 'trybie trudności'))
        y_offset += 2
        self.scroutput(y_offset, 0, "|  Nr  |  Nick   |   Ruchy    |     Tryb     |")
        y_offset += 1
        self.scroutput(y_offset, 0, "|------|---------|------------|--------------|")
        y_offset += 1
        for record in leaderboard:
            self.scroutput(y_offset, 0, record)
            y_offset += 1

        y_offset += 1

        self.scroutput(y_offset, 0, 'Aby zmienić sortowanie, naciśnij klawisz E.')
        self.scroutput(y_offset + 1, 0, 'Aby zresetować ranking, naciśnij klawisz R.')
        self.scroutput(y_offset + 2, 0, 'Aby powrócić do menu, naciśnij klawisz Q.')
        if confirmation:
            self.scroutput(y_offset + 4, 0, '!- Naciśnij ponownie klawisz R, aby potwierdzić reset rankingu. -!')
        choice = self.stdscr.getch()
        return choice

    def game_over_won(self, steps, is_hard_mode, game_over_pointer):
        title = r"""
 /$$      /$$ /$$     /$$ /$$$$$$  /$$$$$$$  /$$     /$$ /$$      /$$  /$$$$$$   /$$$$$$  /$$$$$$$$ /$$
| $$  /$ | $$|  $$   /$$//$$__  $$| $$__  $$|  $$   /$$/| $$  /$ | $$ /$$__  $$ /$$__  $$|_____ $$ | $$
| $$ /$$$| $$ \  $$ /$$/| $$  \__/| $$  \ $$ \  $$ /$$/ | $$ /$$$| $$| $$  \ $$| $$  \__/     /$$/ | $$
| $$/$$ $$ $$  \  $$$$/ | $$ /$$$$| $$$$$$$/  \  $$$$/  | $$/$$ $$ $$| $$$$$$$$|  $$$$$$     /$$/  | $$
| $$$$_  $$$$   \  $$/  | $$|_  $$| $$__  $$   \  $$/   | $$$$_  $$$$| $$__  $$ \____  $$   /$$/   |__/
| $$$/ \  $$$    | $$   | $$  \ $$| $$  \ $$    | $$    | $$$/ \  $$$| $$  | $$ /$$  \ $$  /$$/        
| $$/   \  $$    | $$   |  $$$$$$/| $$  | $$    | $$    | $$/   \  $$| $$  | $$|  $$$$$$/ /$$$$$$$$ /$$
|__/     \__/    |__/    \______/ |__/  |__/    |__/    |__/     \__/|__/  |__/ \______/ |________/|__/                                                                                                 
"""
        self.stdscr.clear()
        self.scroutput(0, 0, title)
        y_offset = 10 # wysokosc tytulu ASCII
        first_line = '-- GRATULACJE! WYGRAŁEŚ GRĘ --'
        self.center_string(first_line, 103, y_offset)
        y_offset += 1
        self.center_string('|- W LICZBIE RUCHÓW: {} -|'.format(steps), 103, y_offset)
        y_offset += 1
        if is_hard_mode:
            self.center_string('|-- W TRYBIE: TRUDNYM --|', 103, y_offset)
        else:
            self.center_string('|-- W TRYBIE: ŁATWYM --|', 103, y_offset)
        y_offset += 3
        self.scroutput(y_offset, 0, 'Czy chcesz dodać nick do wyniku w rankingu?')
        y_offset += 1
        self.scroutput(y_offset, 0, 'Wybierz opcję (użyj klawiszy W oraz S):')
        y_offset += 1

        game_over_options = ['Tak', 'Nie']
        for i, option in enumerate(game_over_options):
            color = curses.color_pair(4) if i == game_over_pointer else self.def_color
            napis = ('> ' + option) if (i == game_over_pointer) else option
            self.scroutput(y_offset, 0, napis, color)
            y_offset += 1

        choice = self.stdscr.getch()
        return choice
    
    def enter_nickname(self, nick):
        self.stdscr.clear()
        title = 'Wpisz na klawiaturze swój nick (maks. 5 znaków):'
        self.scroutput(0, 0, title)
        
        start_x_nick = int((len(title) - 10) / 2 + 1)


        # wizualizacja ksywki tak jak w starych grach
        for i in range(5):
            char_to_display = "_"
            color = self.def_color
            
            if i < len(nick): 
                char_to_display = nick[i]
                if i == len(nick) - 1:
                    color = curses.color_pair(4) 
            elif i == len(nick):
                color = curses.color_pair(4)
            
            self.scroutput(2, start_x_nick + (i * 2), char_to_display, color)


        self.scroutput(4, 0, 'Aby zatwierdzić nick, naciśnij klawisz Enter.')
        self.scroutput(5, 0, 'Aby usunąć ostatni znak, naciśnij klawisz Backspace.')


        self.stdscr.refresh()
        choice = self.stdscr.getch()
        return choice#