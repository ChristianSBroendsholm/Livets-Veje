import pygame as pg
import random
import textwrap

# Setup
pg.init()
background = pg.image.load("Slange board.png")
clock = pg.time.Clock()
width = background.get_width()
height = background.get_height()
screen = pg.display.set_mode((width, height))
pg.display.set_caption("Livets Veje")
tick = 0

rolled_msg = ""

def fill_gradient(surface, color, gradient, rect=None, border_radius=0, vertical=True, forward=True):
    # Kilde: https://www.pygame.org/wiki/GradientCode
    """fill a surface with a gradient pattern
    Parameters:
    color -> starting color
    gradient -> final color
    rect -> area to fill; default is surface's rect
    vertical -> True=vertical; False=horizontal
    forward -> True=forward; False=reverse
    """
    if border_radius == 0:
        if rect is None: rect = surface.get_rect()
        x1,x2 = rect.left, rect.right
        y1,y2 = rect.top, rect.bottom
        if vertical: h = y2-y1
        else:        h = x2-x1
        if forward: a, b = color, gradient
        else:       b, a = color, gradient
        rate = (
            float(b[0]-a[0])/h,
            float(b[1]-a[1])/h,
            float(b[2]-a[2])/h
        )
        fn_line = pg.draw.line
        if vertical:
            for line in range(y1,y2):
                color = (
                    min(max(a[0]+(rate[0]*(line-y1)),0),255),
                    min(max(a[1]+(rate[1]*(line-y1)),0),255),
                    min(max(a[2]+(rate[2]*(line-y1)),0),255)
                )
                fn_line(surface, color, (x1,line), (x2,line))
        else:
            for col in range(x1,x2):
                color = (
                    min(max(a[0]+(rate[0]*(col-x1)),0),255),
                    min(max(a[1]+(rate[1]*(col-x1)),0),255),
                    min(max(a[2]+(rate[2]*(col-x1)),0),255)
                )
                fn_line(surface, color, (col,y1), (col,y2))
    
    # Lav en midlertidig surface til gradienten
    if border_radius > 0:
        gradient_surf = pg.Surface((rect.width, rect.height))
        fill_gradient(gradient_surf, color, gradient, vertical=vertical, forward=forward)
    
        # Lav maske med rundede hjørner
        mask = pg.Surface((rect.width, rect.height), pg.SRCALPHA)
        pg.draw.rect(mask, (255, 255, 255), mask.get_rect(), border_radius=border_radius)

        # Kombiner gradient og maske
        gradient_surf = gradient_surf.convert_alpha()
        gradient_surf.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)

        # Tegn det hele på det endelige surface
        surface.blit(gradient_surf, rect.topleft)


def dice_roll():
    dice_size = (100, 100)
    global dice
    dice = pg.Surface(dice_size, pg.SRCALPHA)
    dice_coords = {"x": width - 200, "y": height - 75}
    
    def choose_num():
        w, h = dice.get_size()
        r = w / 10  # Prikradius proportional med størrelse

        # Relative positioner (x%, y%)
        positions = {
            "topLeft": (0.25, 0.25),
            "topRight": (0.75, 0.25),
            "midLeft": (0.25, 0.50),
            "mid": (0.50, 0.50),
            "midRight": (0.75, 0.50),
            "botLeft": (0.25, 0.75),
            "botRight": (0.75, 0.75),
        }
        coords = {k: (int(x * w), int(y * h)) for k, (x, y) in positions.items()}

        dice_val = random.randint(1, 6)

        if dice_val == 1:
            pg.draw.circle(dice, pg.Color('white'), coords["mid"], r)
        elif dice_val == 2:
            pg.draw.circle(dice, pg.Color('white'), coords["topLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botRight"], r)
        elif dice_val == 3:
            pg.draw.circle(dice, pg.Color('white'), coords["topLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["mid"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botRight"], r)
        elif dice_val == 4:
            pg.draw.circle(dice, pg.Color('white'), coords["topLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["topRight"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botRight"], r)
        elif dice_val == 5:
            pg.draw.circle(dice, pg.Color('white'), coords["topLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["topRight"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botRight"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["mid"], r)
        elif dice_val == 6:
            pg.draw.circle(dice, pg.Color('white'), coords["topLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["topRight"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["midLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["midRight"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botLeft"], r)
            pg.draw.circle(dice, pg.Color('white'), coords["botRight"], r)

        return dice_val

    # Rul animation
    for i in range(20):
        pg.draw.rect(dice, pg.Color('red'), (0, 0, *dice_size), border_radius=10)
        dice_num = choose_num()
        screen.blit(dice, (dice_coords["x"] - dice_size[0] // 2,
                           dice_coords["y"] - dice_size[1] // 2))
        pg.display.flip()

        if i == 19:
            pg.time.delay(1000)
        else:
            pg.time.delay(10 * i)

    # Vis besked i ét sekund uden at blokere
    print(f"Du rullede {dice_num}")
    global rolled_msg, rolled_msg_until
    rolled_msg = "Du rullede " + str(dice_num)
    rolled_msg_until = pg.time.get_ticks() + 1000
    
    return dice_num

COLOR_INACTIVE = pg.Color('lightskyblue3')
COLOR_ACTIVE = pg.Color('dodgerblue2')
FONT = pg.font.Font(None, 32)

class InputBox:
#Kilde: https://stackoverflow.com/questions/46390231/how-can-i-create-a-text-input-box-with-pygame
    def __init__(self, x, y, w, h, text=''):
        self.rect = pg.Rect(x, y, w, h)
        self.color = COLOR_INACTIVE
        self.text = text
        self.txt_surface = FONT.render(text, True, self.color)
        self.active = False
        self.input = ""
    def handle_event(self, event):
        if event.type == pg.MOUSEBUTTONDOWN:
            # If the user clicked on the input_box rect.
            if self.rect.collidepoint(event.pos):
                # Toggle the active variable.
                if self.text == "Skriv her":
                    self.text = ""
                    self.txt_surface = FONT.render(self.text, True, self.color)
                self.active = not self.active
            else:
                self.active = False
            # Change the current color of the input box.
            self.color = COLOR_ACTIVE if self.active else COLOR_INACTIVE
        if event.type == pg.KEYDOWN:
            if self.active:
                if event.key == pg.K_RETURN:
                    self.input = self.text
                    self.text = ''
                elif event.key == pg.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    self.text += event.unicode
                # Re-render the text.
                self.txt_surface = FONT.render(self.text, True, self.color)

    def update(self, w, characters_per_line):
        # Bryd tekst i flere linjer, så den kan passe i kortet
        # Wrap teksten i flere linjer
        if self.txt_surface.get_width() > w:
            wrapped_lines = textwrap.wrap(self.text, width=characters_per_line)  # width i antal tegn
            
            # Lav en ny surface til multiline tekst
            line_surfaces = [FONT.render(line, True, self.color) for line in wrapped_lines]
            height = sum(s.get_height() for s in line_surfaces)
            width = max(s.get_width() for s in line_surfaces)
            
            self.txt_surface = pg.Surface((width, height), pg.SRCALPHA)
            
            # Tegn linjerne under hinanden
            y = 0
            for line_surf in line_surfaces:
                self.txt_surface.blit(line_surf, (0, y))
                y += line_surf.get_height()

    def draw(self, screen):
        # Blit the text.
        screen.blit(self.txt_surface, (self.rect.x+5, self.rect.y+5))
        # Blit the rect.
        pg.draw.rect(screen, self.color, self.rect, 2)

class Player:
    def __init__(self):
        self.age = 0
        self.pos = board.tiles[int(self.age / 3)]
        self.money = 0
        self.hearts = 0
        
    def update_pos(self):
        self.pos = board.tiles[int(self.age / 3)]

    def show(self):
        pg.draw.circle(screen, pg.Color("black"), (self.pos[0], self.pos[1] - 6), 8)
        pg.draw.circle(screen, pg.Color("black"), (self.pos[0], self.pos[1] + 6), 11, draw_top_left=True, draw_top_right=True)
        pg.draw.circle(screen, pg.Color("antiquewhite"), (self.pos[0], self.pos[1] - 6), 5)
        pg.draw.circle(screen, pg.Color("antiquewhite"), (self.pos[0], self.pos[1] + 6), 8, draw_top_left=True, draw_top_right=True)
    
    def show_stats(self):
        if self.age < 15:
            self.stage = "Barn"
        elif self.age < 30:
            self.stage = "Ung"
        elif self.age < 45:
            self.stage = "Voksen"
        elif self.age < 60:
            self.stage = "Senior"
        elif self.age < 75:
            self.stage = "Ældre"
        stat_list = []
        stat_font = pg.font.SysFont(None, 48)
        stat_font.set_underline(True)

        stat_shadow = pg.font.SysFont(None, 48)
        stat_shadow.set_bold(True)
        stat_shadow.set_underline(True)

        stat_list.append(stat_shadow.render(f"Penge: {self.money}", True, (0, 0, 0)))
        stat_list.append(stat_font.render(f"Penge: {self.money}", True, (255, 255, 255)))

        stat_list.append(stat_shadow.render(f"Hjerter: {self.hearts}", True, (0, 0, 0)))
        if self.hearts >= 0:
            stat_list.append(stat_font.render(f"Hjerter: {self.hearts}", True, pg.Color("green")))
        else:
            stat_list.append(stat_font.render(f"Hjerter: {self.hearts}", True, pg.Color("red")))


        stat_list.append(stat_shadow.render(f"Alder: {self.age}", True, (0, 0, 0)))
        stat_list.append(stat_font.render(f"Alder: {self.age}", True, (255, 255, 255)))

        stat_list.append(stat_shadow.render(f"{self.stage}", True, (0, 0, 0)))
        stat_list.append(stat_font.render(f"{self.stage}", True, (255, 255, 255)))

        
        spacing = 0
        for i, stat in enumerate(stat_list):
            if i % 2 == 0:
                spacing += 1
            screen.blit(stat, (20, 40 * spacing))
        
        
class Snake:
    def __init__(self):
        self.age = 0
        self.pos = board.tiles[int(self.age / 3)]
        self.active = False
    
    def update_pos(self):
        self.pos = board.tiles[int(self.age / 3)]

    def show(self):
        pg.draw.circle(screen, pg.Color("green"), self.pos, 16)
        pg.draw.circle(screen, pg.Color("red"), (self.pos[0], self.pos[1] - 10), 8, draw_top_left=True, draw_top_right=True)
        pg.draw.circle(screen, pg.Color("black"), (self.pos[0] - 8, self.pos[1]), 4)
        pg.draw.circle(screen, pg.Color("black"), (self.pos[0] + 8, self.pos[1]), 4)

class Board:
    def __init__(self):
        self.tiles = [
(31, 466), (51, 420), (74, 377), (101, 331), (130, 276), (175, 225),
(231, 212), (274, 253), (293, 323), (311, 397), (340, 462), (397, 510),
(476, 510), (536, 466), (575, 399), (605, 328), (633, 260), (688, 224),
(724, 271), (735, 331), (748, 393), (763, 450), (809, 494), (867, 503),
(918, 489), (0, 0), (0, 0)
    ]

board = Board()
player = Player()
snake = Snake()


class Card:
    def __init__(self, y = 168 / 2, w = 108, h = 168, text = "", value = {}):
        self.y = y
        self.w = w
        self.h = h
        self.col1 = ()
        self.col2 = ()
        self.text = text
        self.value = value
        self.scale = 0.9
        self.active = False
        self.animate = False
        self.animate2 = False
        # Tager navn på class, fjerner "_card" og sætter det til store bogstaver.
        self.title = self.__class__.__name__.replace("_card", "").upper()


    def pick_card(self):
        # Placeholder for card picking logic
        pass

    def show(self):

        card_rect_border = pg.Rect(0, 0, self.w * self.scale, self.h * self.scale)
        self.rect = card_rect_border
        card_rect_border.center = (self.x, self.y)

        card_rect_gradient = pg.Rect(0, 0, (self.w - 6) * self.scale, (self.h - 6) * self.scale)
        card_rect_gradient.center = (self.x, self.y)

        fill_gradient(screen, self.col2, self.col1, rect=card_rect_border, border_radius=5 * int(self.scale + 2), vertical=True, forward=False)
        
        fill_gradient(screen, self.col1, self.col2, rect=card_rect_gradient, border_radius=5 * int(self.scale + 2), vertical=True, forward=False)

        title_font = pg.font.SysFont(None, int(24 * self.scale))
        title_text = title_font.render(self.title, True, (255, 255, 255))
        
        font_i = 0
        # Hvis tekstens bredde er for stor, gør font mindre
        while title_text.get_width() > 95 * self.scale:
            font_i += 1
            title_font = pg.font.SysFont(None, int((24 - font_i ) * self.scale))
            title_text = title_font.render(self.title, True, (255, 255, 255))

        title_rect = title_text.get_rect(center=(card_rect_gradient.centerx, card_rect_gradient.top + 20 * self.scale))
        screen.blit(title_text, title_rect)

    def display_text(self, rect, x_pad = 12, y_pad = 40, text = None, characters_per_line = 26, font_size = 10):
        if text == None:
            text = self.text
            
        self.card_font = pg.font.SysFont(None, int(font_size * self.scale))
        self.card_text = self.card_font.render(text, True, (255, 255, 255))

        self.card_rect = self.card_text.get_rect(left=rect.x + x_pad * self.scale, centery=rect.top + y_pad * self.scale)
        
        
        wrapped_lines = textwrap.wrap(text, width=characters_per_line)  # width i antal tegn
            
        # Lav en ny surface til multiline tekst
        line_surfaces = [self.card_font.render(line, True, (255, 255, 255)) for line in wrapped_lines]
        height = sum(s.get_height() for s in line_surfaces)
        width = max(s.get_width() for s in line_surfaces)
            
        self.card_text = pg.Surface((width, height), pg.SRCALPHA)
            
        # Tegn linjerne under hinanden
        y = 0
        for line_surf in line_surfaces:
            self.card_text.blit(line_surf, (0, y))
            y += line_surf.get_height()
        screen.blit(self.card_text, self.card_rect) 

class Info_card(Card):
    def __init__(self, text = ""):
        super().__init__(text = text)
        # Kilde til gradient: https://www.b3multimedia.ie/beautiful-color-gradients-for-your-next-design-project/
        self.col1 = (255, 195, 115)
        self.col2 = (255, 95, 111)
        self.x = width / 2
        self.y = height / 2
        self.called = False


class Dilemma_card(Card):
    def __init__(self, text = "", option1 = None, option1_val = {}, option2 = None, option2_val = {}):
        super().__init__(text = text)
        self.col1 = (0, 160, 230)
        self.col2 = (45, 50, 145)
        self.x = 108/2 + 0 * 108 + 400
        self.option1 = option1
        self.option1_val = option1_val
        self.option2_val = option2_val
        self.option2 = option2
        

class Chance_card(Card):
    def __init__(self, text = "", value={}):
        super().__init__(text = text, value=value)
        self.col1 = (100, 100, 100)
        self.col2 = (40, 40, 40)
        self.x = 108/2 + 1 * 108 + 400


class Ressource_card(Card):
    def __init__(self, text = "", value={}):
        super().__init__(text = text, value=value)
        self.col1 = (241, 222, 120)
        self.col2 = (172, 113, 43)
        self.x = 108/2 + 2 * 108 + 400
        # Der er brugt farver fra her:
        # https://www.vecteezy.com/free-vector/gold-gradient-texture


class Udfordring_card(Card):
    def __init__(self, text = "", answer = None, correct_val = None, incorrect_val = None):
        super().__init__(text = text)
        self.col1 = (255, 40, 70)
        self.col2 = (160, 30, 30)
        self.x = 108/2 + 3 * 108 + 400
        self.answer = answer
        self.correct_val = correct_val
        self.incorrect_val = incorrect_val
        self.input_rect = InputBox(0, 0, self.w * self.scale, 80 * self.scale, "Skriv her")
        self.input_rect.rect.center = (self.x, self.y + 40 * self.scale)
        
    def check_answer(self,event):
        if event.type == pg.KEYDOWN and event.key == pg.K_RETURN:
            self.animate2 = True

            if self.input_rect.input.casefold() == self.answer.casefold():
                player.money += self.correct_val
            else:
                player.money += self.incorrect_val


class Kærlighed_card(Card):
    def __init__(self, text = "", value={}):
        super().__init__(text = text, value=value)
        self.col1 = (215, 0, 210)
        self.col2 = (140, 30, 156)
        self.x = 108/2 + 4 * 108 + 400


class Slangebryder_card(Card):
    def __init__(self, text = "", damage = None):
        super().__init__(text = text)
        self.col1 = pg.Color("chartreuse")
        self.col2 = pg.Color("chartreuse4")
        self.x = 108/2 + 5 * 108 + 400
        self.damage = damage
        
    def damage_snake(self):
        if snake.age > 0:
            snake.age -= self.damage
        else:
            player.money += 100


class Milepæl_card(Card):
    def __init__(self, text = "", value = {}):
        super().__init__(text = text)
        self.col1 = (40, 180, 70)
        self.col2 = (30, 90, 70)
        self.x = width / 2
        self.y = height / 2
        self.value = value
        self.called = False
        
        

card_class_list = [Dilemma_card, Chance_card, Ressource_card, Udfordring_card, Kærlighed_card, Slangebryder_card]

display_card_list = []
for card in card_class_list:
    display_card_list.append(card())


info_list = [Info_card(text="Velkommen til Livets Veje. Du er i kampen mod det onde, men du skal bevise din barmhjertighed for at undslippe. Når du ruller, bliver du tre år ældre. Har du over 500 penge, kan du rulle et kort uden at blive ældre."), Info_card(text="Slangen er nu efter dig. Har du en negativ mængde hjerter, bevæger slangen sig to gange, når du ruller. Hvis du har nul hjerter eller derover, vil den kun bevæge sig én gang.")]
dilemma_list = [Dilemma_card(text="Du filmer din ven, hvor de falder af sin cykel. Lægger du det ud på internettet for penge?", option1="Ja", option1_val = {"money": 300, "hearts": -1}, option2="Nej", option2_val = {"money": 0, "hearts": 1}), Dilemma_card(text="Du finder en pung med penge og et kort, hvor der står et telefonnummer.", option1="Tag penge", option1_val = {"money": 500, "hearts": -1}, option2="Nej", option2_val = {"money": 0, "hearts": 2}), Dilemma_card(text="Du bliver tilbudt at arbejde sort og tjene ekstra.", option1="Ja", option1_val={"money": 400, "hearts": -1}, option2="Nej", option2_val={"money": 0, "hearts": 1})]
chance_list = [Chance_card(text="Du blev sur og skældede din ven ud.", value={"money": 0, "hearts": -1}), Chance_card(text="Du bliver ansat på et nyt job.", value={"money": 300, "hearts": 0}), Chance_card(text="Du donerer til en hjemløs.", value={"money": -200, "hearts": 1}), Chance_card(text="Din cykel bliver stjålet.", value={"money": -200, "hearts": 0}), Chance_card(text="En ven inviterer dig til en fest, som du tager med til.", value={"money": -100, "hearts": 1})]
ressource_list = [Ressource_card(text="Guds velsignelse: 400 penge falder fra himlen.", value={"money": 400, "hearts": 0}), Ressource_card(text="Du finder en gammel sparegris.", value={"money": 200, "hearts": 0}), Ressource_card(text="Du får et gavekort af dine forældre.", value={"money": 100, "hearts": 0})]
udfordring_list = [Udfordring_card(text="Hvem byggede arken?", answer="Noa", correct_val=400, incorrect_val= -200), Udfordring_card(text="Hvor mange disciple havde Jesus?", answer="12", correct_val=300, incorrect_val=-100), Udfordring_card(text="Hvad hed Jesus' mor?", answer="Maria", correct_val=200, incorrect_val=-200)]
kærlighed_list = [Kærlighed_card(text="Du siger prosit efter en person nyser.", value={"money": 0, "hearts": 1}), Kærlighed_card(text="Du trøster en, der græder.", value={"money": 0, "hearts": 1}), Kærlighed_card(text="Du hjælper en ældre med at bære varer.", value={"money": 0, "hearts": 1}), Kærlighed_card(text="Du besøger en syg ven.", value={"money": 0, "hearts": 1}), Kærlighed_card(text="Du tilgiver en, der har såret dig.", value={"money": 0, "hearts": 2})]
slangebryder_list = [Slangebryder_card(text="Du lader ikke slangen snyde dig.", damage=3)]
milepæl_list = [Milepæl_card(text="Du bliver konfirmeret. Det voksne liv kræver stor barmhjertighed, så du mister nogle hjerter.", value={"money": 1500, "hearts": -5}), Milepæl_card(text="Du bliver gift. Det er dyrt, men det sikrer kærlighed til dine dages ende.", value={"money": -1000, "hearts": 5})]
all_cards_list = []
all_cards_list.append([dilemma_list, chance_list, ressource_list, udfordring_list, kærlighed_list, slangebryder_list, milepæl_list, info_list])

all_cards_list = all_cards_list[0]


active_type = None
current_card = None
running = True

def make_roll_button():
    roll_button_w = 400
    roll_button_h = 50

    global roll_button
    roll_button = pg.Rect(width/2 - 200, height - 75, roll_button_w, roll_button_h)
    roll_button_shadow = roll_button.copy()
    roll_button_shadow.x += 5
    roll_button_shadow.y += 3

    pg.draw.rect(screen, pg.Color('black'), roll_button_shadow, 16, border_radius=20)
    pg.draw.rect(screen, (200, 0, 0), roll_button, border_radius=20)

    roll_font = pg.font.SysFont(None, 32)
    roll_text = roll_font.render("RUL", True, (255, 255, 255))
    roll_size = roll_text.get_size()

    screen.blit(roll_text, (roll_button.x + roll_button.w/2 - roll_size[0]/2, roll_button.y + roll_button.h/3))

def make_buy_button():
    buy_button_w = 120
    buy_button_h = 80

    global buy_button
    buy_button = pg.Rect(width/2 - 300, 20, buy_button_w, buy_button_h)
    buy_button_shadow = buy_button.copy()
    buy_button_shadow.x += 5
    buy_button_shadow.y += 3

    pg.draw.rect(screen, pg.Color('black'), buy_button_shadow, 16)
    pg.draw.rect(screen, pg.Color("orange"), buy_button)

    buy_font = pg.font.SysFont(None, 24)
    buy_text = buy_font.render("Køb kort:", True, (255, 255, 255))
    if player.money >= 500:
        buy_text2 = buy_font.render("500 penge", True, pg.Color("green"))
    else:
        buy_text2 = buy_font.render("500 penge", True, pg.Color("red"))
    buy_size = buy_text.get_size()

    screen.blit(buy_text, (buy_button.x + buy_button.w/2 - buy_size[0]/2, buy_button.y + buy_button.h/3))
    screen.blit(buy_text2, (buy_button.x + buy_button.w/2 - buy_size[0]/2, buy_button.y + buy_button.h/3 + 15))

t = 0
card_animate = False
any_card_active = False
end_rect = pg.Rect(0, 0, width + 500, height + 500)
end_rect.center = (width/2, height/2)
end_font = pg.font.SysFont(None, 42, bold=True)
num_font = pg.font.SysFont(None, 18, bold=True)

# main loop
while running:
    screen.blit(background, (0, 0))

    for i in range(len(board.tiles) - 2):
        pg.draw.circle(screen, (50, 50, 100), board.tiles[i], 12)
        num_text = num_font.render(str(i+1), True, (255, 255, 255))
        num_size = num_text.get_size()
        screen.blit(num_text, (board.tiles[i][0] - num_size[0]/2, board.tiles[i][1] - num_size[1]/2))

    player.show()
    player.show_stats()

    if snake.active:
        snake.show()


    if rolled_msg and pg.time.get_ticks() < rolled_msg_until:
        rolled_font = pg.font.SysFont(None, 48)
        rolled_text = rolled_font.render(rolled_msg, True, (0, 0, 0))
        rolled_size = rolled_text.get_size()
        screen.blit(rolled_text, (width/2 - rolled_size[0]/2, height - 100 - rolled_size[1]/2))
    else:
        rolled_msg = ""
    
    make_roll_button()
    make_buy_button()
    events = pg.event.get()
    for card in display_card_list:
        if active_type != type(card):
            card.show()
    #pg.draw.rect(screen, pg.Color("white"), end_rect)
    for list in all_cards_list:
        for card in list:
            if card.active:
               card.show()
               active_type = type(card)
            
    for event in events:

        #if current_card.active:
        if current_card:
            
            if active_type == Udfordring_card: 
                current_card.input_rect.handle_event(event)
                current_card.input_rect.update(current_card.input_rect.rect.w, 21)
                current_card.check_answer(event)

        if event.type == pg.QUIT:
            running = False

        if event.type == pg.MOUSEBUTTONDOWN:
            if current_card:
                if current_card.active:
                    if active_type in (Chance_card, Ressource_card, Kærlighed_card, Slangebryder_card, Milepæl_card, Info_card):
                            if current_card.accept_button.collidepoint(event.pos):
                                if active_type == Slangebryder_card:
                                    if snake.active:
                                        current_card.damage_snake()
                                        snake.update_pos()
                                    else:
                                        player.money += 100
                                elif active_type != Info_card:
                                    player.money += current_card.value["money"]
                                    player.hearts += current_card.value["hearts"]   
                                current_card.animate2 = True


                    if active_type == Dilemma_card:
                        if current_card.option1_button.collidepoint(event.pos):
                            player.money += current_card.option1_val["money"]
                            player.hearts += current_card.option1_val["hearts"]
                            current_card.animate2 = True

                        if current_card.option2_button.collidepoint(event.pos):
                            player.money += current_card.option2_val["money"]
                            player.hearts += current_card.option2_val["hearts"]
                            current_card.animate2 = True

            if roll_button.collidepoint(event.pos) and event.button == 1 and any_card_active == False:
                any_card_active = True
                dice_num = dice_roll()
                print(random.choice(all_cards_list[dice_num - 1]))
                current_card = random.choice(all_cards_list[dice_num - 1])
                current_card.animate = True
                original_x = current_card.x
                original_y = current_card.y
                original_scale = current_card.scale

                player.age += 3
                player.update_pos()

                if snake.active and player.hearts >= 0:
                    snake.age += 3
                elif snake.active:
                    snake.age += 6
                snake.update_pos()

            if buy_button.collidepoint(event.pos) and event.button == 1 and any_card_active == False and player.money >= 500:
                player.money -= 500
                any_card_active = True
                dice_num = dice_roll()
                print(random.choice(all_cards_list[dice_num - 1]))
                current_card = random.choice(all_cards_list[dice_num - 1])
                current_card.animate = True
                original_x = current_card.x
                original_y = current_card.y
                original_scale = current_card.scale 
            
                
            """
            elif roll_button.collidepoint(event.pos) and event.button == 3:
                any_card_active = True
                current_card.animate = True
                original_x = current_card.x
                original_y = current_card.y
                original_scale = current_card.scale
            """

    if player.age == 0 and any_card_active == False and info_list[0].called == False:
        any_card_active = True
        current_card = info_list[0]
        current_card.animate = True
        original_x = info_list[0].x
        original_y = info_list[0].y
        original_scale = info_list[0].scale
        info_list[0].called = True

    if player.age == 15 and any_card_active == False and info_list[1].called == False:
        any_card_active = True
        current_card = info_list[1]
        current_card.animate = True
        original_x = info_list[1].x
        original_y = info_list[1].y
        original_scale = info_list[1].scale
        info_list[1].called = True

    if player.age == 15 and any_card_active == False and milepæl_list[0].called == False:
        # Denne skal altid være milepæl_list til index 0
        any_card_active = True
        current_card = milepæl_list[0]
        current_card.animate = True
        original_x = milepæl_list[0].x
        original_y = milepæl_list[0].y
        original_scale = milepæl_list[0].scale
        milepæl_list[0].called = True
        snake.active = True

    if player.age == 30 and any_card_active == False and milepæl_list[1].called == False:
        # Denne skal altid være milepæl_list til index 0
        any_card_active = True
        current_card = milepæl_list[1]
        current_card.animate = True
        original_x = milepæl_list[1].x
        original_y = milepæl_list[1].y
        original_scale = milepæl_list[1].scale
        milepæl_list[1].called = True

    if current_card:
        if current_card.animate:
            active_type = type(current_card)

            current_card.show()
            current_card.x = pg.math.lerp(original_x, width/2, t)
            current_card.y = pg.math.lerp(original_y, height/2, t)
            current_card.scale = pg.math.lerp(original_scale, 3, t)
            if active_type == Udfordring_card: 
                current_card.input_rect = InputBox(0, 0, (current_card.w - 20) * current_card.scale, 60 * current_card.scale, "Skriv her")
                current_card.input_rect.rect.center = (current_card.x, current_card.y + 40 * current_card.scale)
            t += 0.02
            
            if t >= 1:
                t = 1
                current_card.active = True
                current_card.animate = False

        if current_card.animate2:
            current_card.active = False
            current_card.show()
            current_card.x = pg.math.lerp(original_x, width/2, t)
            current_card.y = pg.math.lerp(original_y, height/2, t)
            current_card.scale = pg.math.lerp(original_scale, 3, t)
            if active_type == Udfordring_card: 
                current_card.input_rect = InputBox(0, 0, (current_card.w - 20) * current_card.scale, 60 * current_card.scale, "Skriv her")
                current_card.input_rect.rect.center = (current_card.x, current_card.y + 40 * current_card.scale)
            t -= 0.02

            if t <= 0:
                any_card_active = False
                active_type = None
                t=0
                current_card.animate2 = False


        # Tegn ting aktiv afhængig af korttype
        if current_card.active:
            
            if active_type == Udfordring_card: 
                current_card.display_text(current_card.rect, y_pad = 80, text = f"Penge: {current_card.correct_val} hvis korrekt", font_size=11)
                current_card.display_text(current_card.rect, y_pad = 90, text = f"Penge: {current_card.incorrect_val} hvis forkert", font_size=11)
                current_card.input_rect.draw(screen)

            if active_type in (Chance_card, Ressource_card, Kærlighed_card, Slangebryder_card, Milepæl_card, Info_card):
                current_card.accept_button = pg.Rect(0,0, 108*3/4 * current_card.scale, 40 * current_card.scale)
                current_card.accept_button.center=(current_card.x, current_card.y + 120)
                pg.draw.rect(screen, pg.Color("red"), current_card.accept_button)
                if active_type != Info_card:
                    current_card.display_text(current_card.accept_button, x_pad = 12, y_pad = 8, text = "Accepter", font_size=18)

                if active_type == Slangebryder_card:
                    if snake.age > 0:
                        current_card.display_text(current_card.accept_button, x_pad = 12, y_pad = 20, text = "Slangen forsinkes med 1 tur.", characters_per_line=12)
                    else:
                        current_card.display_text(current_card.accept_button, x_pad = 12, y_pad = 20, text = "Penge: 100")
                elif active_type != Info_card:
                    if current_card.value["money"] != 0:
                        current_card.display_text(current_card.accept_button, x_pad = 12, y_pad = 20, text=f"Penge: {current_card.value["money"]}")
                        if current_card.value["hearts"] != 0:
                            current_card.display_text(current_card.accept_button, x_pad = 12, y_pad = 30, text=f"Hjerter: {current_card.value["hearts"]}")
                    else: 
                        current_card.display_text(current_card.accept_button, x_pad = 12, y_pad = 20, text=f"Hjerter: {current_card.value["hearts"]}")
                else:
                    current_card.display_text(current_card.accept_button, x_pad = 22, y_pad = 20, text=f"OKAY", font_size=18)

            if active_type == Dilemma_card:
                current_card.option1_button = pg.Rect(0,0, 108*4/9 * current_card.scale, 40 * current_card.scale)
                current_card.option1_button.center=(current_card.x - current_card.w * 7 / 10, current_card.y + 120)

                current_card.option2_button = pg.Rect(0,0, 108*4/9 * current_card.scale, 40 * current_card.scale)
                current_card.option2_button.center=(current_card.x + current_card.w * 7 / 10, current_card.y + 120)

                pg.draw.rect(screen, pg.Color("blue"), current_card.option1_button)
                current_card.display_text(current_card.option1_button, x_pad = 3, y_pad = 6, text = current_card.option1, characters_per_line=12, font_size=10)
                current_card.display_text(current_card.option1_button, x_pad = 3, y_pad = 30, text = f"Penge: {current_card.option1_val["money"]}", characters_per_line=12, font_size=8)
                current_card.display_text(current_card.option1_button, x_pad = 3, y_pad = 36, text = f"Hjerter: {current_card.option1_val["hearts"]}", characters_per_line=12, font_size=8)

                pg.draw.rect(screen, pg.Color("red"), current_card.option2_button)
                current_card.display_text(current_card.option2_button, x_pad = 3, y_pad = 6, text = current_card.option2, characters_per_line=10, font_size=10)
                current_card.display_text(current_card.option2_button, x_pad = 3, y_pad = 30, text = f"Penge: {current_card.option2_val["money"]}", characters_per_line=12, font_size=8)
                current_card.display_text(current_card.option2_button, x_pad = 3, y_pad = 36, text = f"Hjerter: {current_card.option2_val["hearts"]}", characters_per_line=12, font_size=8)

            # Tegn tekstboks efter animation 
            current_card.display_text(current_card.rect)


    if player.age == 75 and snake.age >= 75:
        pg.draw.rect(screen, pg.Color("yellow"), end_rect)
        end_text = end_font.render("Kampen mod slangen endte med at være uafgjort.", True, (255, 255, 255))
        end_size = end_text.get_size()
        screen.blit(end_text, (width/2 - end_size[0]/2, height/2 - end_size[1]/2))

    elif player.age == 75:
        pg.draw.rect(screen, pg.Color("green"), end_rect)
        end_text = end_font.render("Uanset hvor hårdt slangen prøvede at snyde dig,", True, (255, 255, 255))
        end_text2 = end_font.render("modstod du ondskaben. Du vandt.", True, (255, 255, 255))
        end_size = end_text.get_size()
        screen.blit(end_text, (width/2 - end_size[0]/2, height/2 - end_size[1]/2))
        screen.blit(end_text2, (width/2 - end_size[0]/2, height/2 + end_size[1]/2))

    elif snake.age >= 75:
        pg.draw.rect(screen, pg.Color("red"), end_rect)
        end_text = end_font.render("Slangen snød dig ind i ondskaben. Du tabte.", True, (255, 255, 255))
        end_size = end_text.get_size()
        screen.blit(end_text, (width/2 - end_size[0]/2, height/2 - end_size[1]/2))

    
    """"        
        if event.type == pg.MOUSEWHEEL:
            
            if event.y == 1:
                for card in display_card_list:
                    card.scale += 0.1
            if event.y == -1:
                for card in display_card_list:
                    card.scale -= 0.1
        """
            

    pg.display.flip()
    tick += 1
    clock.tick(60)