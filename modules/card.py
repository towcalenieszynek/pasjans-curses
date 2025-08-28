# znaki
class Icon:
    KARO = "♦"
    KIER = "♥"
    TREFL = "♣"
    PIK = "♠"
# kolory
class Color:
    RED = (Icon.KARO, Icon.KIER)
    BLACK = (Icon.TREFL, Icon.PIK)
# figury
class Figures:
    all = ['A','2','3','4','5','6','7','8','9','10','J','Q','K']
        

class CardInfo:
    Icon = Icon
    Color = Color
    Figures = Figures



class Card:
    def __init__(self, figure, icon):
        self.figure = figure
        self.icon = icon
        if self.icon in CardInfo.Color.RED:
            self.color = 'RED'
            self.color_pair = 1
        else:
            self.color = 'BLACK'
            self.color_pair = 2
        self.selected = False
        self.covered = True
        self.hinted = False

    def __str__(self):
        if self.covered:
            return '[XX]'
        else:
            return self.figure + self.icon
        
    def uncover(self):
        self.covered = False

    def ui_color(self):
        if self.covered:
            return 3
        else:
            return self.color_pair
        