"""Score model and HUD drawing."""


class Score:
    def __init__(self):
        self.score1 = 0
        self.score2 = 0

    def update(self, player):
        if player == 1:
            self.score1 += 1
        elif player == 2:
            self.score2 += 1

    def draw(self, screen, font, width):
        text1 = font.render(str(self.score1), True, (235, 240, 255))
        text2 = font.render(str(self.score2), True, (235, 240, 255))

        screen.blit(text1, (width * 0.25 - text1.get_width() / 2, 30))
        screen.blit(text2, (width * 0.75 - text2.get_width() / 2, 30))
