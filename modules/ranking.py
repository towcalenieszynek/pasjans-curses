import os, pickle

class RankingRecord:
    def __init__(self, steps, is_hard_mode, nick=''):
        self.steps = steps
        self.tryb = 'Łatwy' if not is_hard_mode else 'Trudny'
        if len(nick) > 5:
            self.nick = nick[:5]
        else:
            self.nick = nick
        pass

class Ranking:
    def __init__(self, file="ranking.pkl"):
        self.path_to_file = os.path.join("save", file)
        self.records = []
        self.last = None
        # self.leaderboard = []
        self.open_file()

    def open_file(self):
        try:
            with open(self.path_to_file, 'rb') as f:
                self.records = pickle.load(f)
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            self.new()

    def dump_to_file(self):
        with open(self.path_to_file, 'wb') as f:
            pickle.dump(self.records, f)
    
    def add(self, record):
        self.records.append(record)
        self.dump_to_file()

    def view(self, sort_by_difficulty=False):
        if not self.last == sort_by_difficulty:
            self.leaderboard = []
            if not sort_by_difficulty:
                self.records.sort(key=lambda x: x.steps)
            else:
                self.records.sort(key=lambda x: x.tryb)
            for i, record in enumerate(self.records):
                    #wzorem jest "|  Nr  |  Nick   |   Ruchy    |     Tryb     |"
                    nr_section = '|'
                    nr_section += (" "*int((6 - len(str(i+1)))/ 2))
                    nr_section += str(i+1)
                    nr_section += (" "*(7 - len(nr_section)))

                    try:
                        nick = record.nick
                    except:
                        nick = '-'
                    nick_section = '|'
                    nick_section += (" "*int((9 - len(nick)) / 2))
                    nick_section += nick
                    nick_section += (" "*(10 - len(nick_section)))

                    steps_section = '|'
                    steps_section += (" "*int((12 - len(str(record.steps))) / 2))
                    steps_section += str(record.steps)
                    steps_section += (" "*(13 - len(steps_section)))

                    tryb_section = '|'
                    tryb_section += (" "*int((14 - len(record.tryb)) / 2))
                    tryb_section += str(record.tryb)
                    tryb_section += (" "*(15 - len(tryb_section)))

                    self.leaderboard.append(nr_section + nick_section + steps_section + tryb_section +'|')

            self.last = sort_by_difficulty
        return self.leaderboard
    
    def new(self):
        self.records = []
        self.dump_to_file()

    def reset_ranking(self):
        self.records = []
        self.dump_to_file()
        self.last = None 
