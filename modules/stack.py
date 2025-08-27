from modules.card import Card, CardInfo, Figures
from collections import deque
import random

class Stack:
    def __init__(self, cards, type, hard_deck=False):
        # cards - lista zawierajaca obiekty klasy Card, reprezentujaca wszystkie karty na stosie
        # type - typ stosu, wyrozniamy 3:
        #   type = main - stos glowny (koncowy), tutaj trafiaja juz gotowe ulozone karty
        #   type = reserve - stos rezerwowy, z niego uzytkownik moze dobierac karty i go dowolnie przekladac, gra sama go tasuje po dojsciu do ostatniego elementu
        #   type = game - stos gry, tutaj na poczatku w funkcji init klasy Pasjans beda sie znajdowaly karty
        self.cards = deque(cards)
        self.type = type
        self.hard_deck = hard_deck
        if self.type == 'reserve':
            self.steps = 0
            self.len = 24
        if self.type == 'main':
            self.contained_icon = None
        # inicjalizacja - ostatnia karta ma byc widoczna
        if hard_deck:
            quantity = len(self.cards) % 3 if len(self.cards) < 3 else 3
            for i in range(quantity):
                self.cards[-(i+1)].uncover()
            pass
        else:
            if len(self.cards) != 0:
                self.cards[-1].uncover()
            pass
    def last(self):
        if not self.empty():
            return self.cards[-1]
        else:
            return None
    def first(self):
        if not self.empty():
            return self.cards[0]
        else:
            return None
    def length(self):
        return len(self.cards)
    def shuffle(self):
        temp = list(self.cards)
        random.shuffle(temp)
        self.cards = deque(temp)
    def add(self, new_card):
        #funkcja dodaje nowa karte na stos, jednocześnie sprawdzajac czy jest to mozliwe - jedyne MIEJSCE GDZIE SPRAWDZA SIĘ WARUNEK ZGODNOŚCI KART Z REGUŁAMI
        if not self.empty():
            if self.type == 'main':
                first_card = self.cards[0]
                # karty musza byc takie same kolorystycznie
                # nie kolorystycznie tylko ikoną!
                if first_card.icon == new_card.icon:
                    # na krolu juz nic nie mozna polozyc
                    if first_card.figure != 'K':
                        # sprawdzanie czy karty nastepuja po sobie i nowa jest wieksza od tej pierwszej na stacku
                        if(Figures.all.index(first_card.figure) - Figures.all.index(new_card.figure)) == -1:
                            # tescik
                            new_card.selected = False
                            self.cards.appendleft(new_card)
                            return True
                return False
            else:
                last_card = self.cards[-1]
                # karty musza byc naprzemiennie kolorystycznie
                if last_card.color != new_card.color:
                    # sprawdzanie czy karty moga byc na sobie polozone w kontekscie nastepstwa figur
                    # na asie juz nic nie mozna polozyc
                    if last_card.figure != 'A':
                        # sprawdzanie czy karty nastepuja po sobie i nowa jest mniejsza od tej ostatniej na stacku
                        if(Figures.all.index(last_card.figure) - Figures.all.index(new_card.figure)) == 1:
                            # tescik
                            new_card.selected = False
                            self.cards.append(new_card)
                            return True
                return False

        else:
            if (self.type == 'main' and new_card.figure == 'A') or (self.type == 'game' and new_card.figure == 'K'):
                new_card.selected = False
                self.cards.append(new_card)
                if self.type == 'main':
                    self.contained_icon = new_card.icon
                return True
            return False
    
    def take(self, pos):
        pos = int(abs(pos))
        return list(self.cards)[pos:]
    
    def empty(self):
        return (len(self.cards) == 0)
    
    def move(self, target_deck, pos):
        ## lista
        if self.type == 'reserve':
            selected = self.last()
            if target_deck.add(selected):
                self.cards.pop()
                if not self.empty():
                    self.step_over(True)
                return True
            return False
        else:
            selected = self.take(pos)
            if target_deck.add(selected[0]):
                self.cards.pop()
                # mozemy miec stack na ktorym jest tylko jedna karta
                # dlatego trzeba sprawdzic przed ustawianiem dalszym czy cards not empty
                if not self.empty():
                    self.cards[-1].covered = False
                    for card in selected[1:]:
                        target_deck.add(card)
                        self.cards.pop()
                        if not self.empty():
                            self.cards[-1].covered = False
                return True
            return False

    def card(self, pos):
        return self.cards[pos]
    
    def step_over(self, from_moving=False):
        #przestawienie ostatniej karty na stosie rezerwowym
        if self.type != 'reserve':
            return
        else:
            if not self.last().selected:
                # zmienila sie wielkosc decku
                if len(self.cards) != self.len:
                    self.len = len(self.cards)
                if self.hard_deck:
                    if len(self.cards) < 3:
                        last_cards_quantity = len(self.cards) % 3
                    else:
                        last_cards_quantity = 3

                    if self.steps + 4 > self.len:
                        # przejrzano wszystkie karty, tasujemy
                        for i in range(last_cards_quantity):
                            self.cards[-(i+1)].covered = True
                        self.shuffle()
                        for i in range(last_cards_quantity):
                            self.cards[-(i+1)].covered = False
                        self.steps = 0
                    else:
                        # przesuwamy ostatnie 3 karty
                        if not from_moving: #pod warunkiem ze nie jest to ruch w wyniku przeniesienia kart
                            for i in range(last_cards_quantity):
                                self.cards[-(i+1)].covered = True
                            self.cards.rotate(3)
                        for i in range(last_cards_quantity):
                            self.cards[-(i+1)].covered = False
                        self.steps += 3
                else:
                    if self.steps + 2 > self.len:
                        # przejrzano wszystkie karty, tasujemy
                        self.last().covered = True
                        self.shuffle()
                        self.last().covered = False
                        self.steps = 0
                    else:
                        if not from_moving: #pod warunkiem ze nie jest to ruch w wyniku przeniesienia kart
                            self.last().covered = True
                            self.cards.rotate(1)
                        self.last().covered = False
                        self.steps += 1
    
    pass