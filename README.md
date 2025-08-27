Pasjans w Konsoli
W pełni funkcjonalna gra Pasjans (Klondike) zaimplementowana w Pythonie, działająca w oknie terminala. Projekt wykorzystuje bibliotekę curses do renderowania interfejsu graficznego w trybie tekstowym.

Główne Funkcje
Dwa poziomy trudności: Gra oferuje tryb łatwy (jedna odkryta karta) i trudny (trzy odkryte karty).

System zapisu i wczytywania: Postęp gry jest automatycznie zapisywany przy każdym ruchu, co pozwala na powrót do rozgrywki w dowolnym momencie.

Historia ruchów: Możliwość cofania i przeglądania 3 ostatnich ruchów za pomocą klawiszy R/T.

System podpowiedzi: Funkcja wskazująca możliwe do wykonania ruchy.

Ranking wyników: Gra zapisuje najlepsze wyniki, które można przeglądać, sortować (wg. liczby ruchów lub poziomu trudności) i resetować.

Obiektowa struktura kodu: Projekt został napisany z użyciem zasad programowania obiektowego, co zapewnia jego modułowość i łatwość w rozbudowie.

Wymagania
Python (wersja 3.x, zalecana <= 3.12, ponieważ nowsze wersje mogą nie być w pełni kompatybilne z windows-curses).

Zależności zawarte w pliku requirements.txt:

windows-curses (dla systemu Windows)

uni-curses (dla systemu Linux)

Instalacja i Uruchomienie

1. Sklonuj repozytorium:
git clone https://github.com/twoja-nazwa-uzytkownika/twoja-nazwa-repozytorium.git
cd twoja-nazwa-repozytorium

2. (Opcjonalnie, ale zalecane) Stwórz i aktywuj wirtualne środowisko:
# Dla Windows
python -m venv venv
venv\Scripts\activate

# Dla macOS/Linux
python3 -m venv venv
source venv/bin/activate

3. Zainstaluj zależności:
pip install -r requirements.txt

4. Uruchom grę:
python game.py

Sterowanie
Klawisz	Akcja
W/A/S/D	Poruszanie się po stosach i kartach
Enter	Wybór / odznaczenie karty do przeniesienia
E	Dobranie karty ze stosu rezerwowego
H	Wyświetlenie podpowiedzi
R / T	Nawigacja po historii ruchów (cofnij/ponów)
L	Wczytanie ostatniego zapisu z menu lub gry
Q	Powrót do menu głównego
