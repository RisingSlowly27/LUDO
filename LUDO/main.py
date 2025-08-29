import pygame, random, sys

pygame.init()
WIDTH = 600
screen = pygame.display.set_mode((WIDTH, WIDTH + 100))
pygame.display.set_caption("Ludo")

# Assets
board_img = pygame.image.load("LUDO/assets/LUDO.jpg")
board_img = pygame.transform.scale(board_img, (WIDTH, WIDTH))
dice_imgs = [pygame.transform.scale(pygame.image.load(f"LUDO/assets/dice/dice{i}.png"), (60, 60)) for i in range(1, 7)]

font = pygame.font.SysFont(None, 30)

# Paths (outer 52)
path = [(260, 527), (260, 492), (259, 452), (261, 415), (261, 376), (220, 337), (183, 338), (146, 339), (108, 338),
        (68, 338), (28, 336), (29, 295), (29, 257), (69, 258), (107, 262), (143, 260), (182, 261), (217, 259),
        (258, 223), (256, 184), (260, 140), (259, 102), (258, 67), (261, 28), (295, 24), (335, 29), (337, 71),
        (336, 106), (337, 146), (338, 184), (333, 222), (375, 260), (416, 260), (452, 262), (490, 261), (528, 262),
        (565, 262), (569, 300), (567, 338), (526, 336), (489, 337), (451, 336), (410, 337), (374, 337), (335, 375),
        (335, 412), (337, 455), (337, 490), (335, 527), (332, 564), (299, 563), (260, 568)]

entry_index = {"Red": 0, "Green": 13, "Yellow": 26, "Blue": 39}

home_coords = {
  "Red": [(96, 506), (161, 504), (161, 441), (96, 441)],
  "Green": [(95, 161), (161, 161), (161, 95), (95, 95)],
  "Yellow": [(505, 161), (439, 161), (439, 95), (505, 95)],
  "Blue": [(505, 505), (439, 505), (439, 439), (505, 439)]
}

home_paths = {
  "Red": [(297, 529), (299, 490), (297, 452), (297, 414), (298, 377), (297, 334)],
  "Green": [(66, 297), (105, 299), (145, 298), (182, 299), (221, 301), (262, 299)],
  "Yellow": [(298, 70), (298, 110), (299, 147), (298, 185), (299, 224), (296, 264)],
  "Blue": [(529, 298), (490, 301), (456, 301), (414, 300), (375, 299), (333, 299)]
}

home_entry_index = {"Red": 50, "Green": 11, "Yellow": 24, "Blue": 37}
N = len(path)
HOME_LEN = len(home_paths["Red"])
SAFE_ZONES = [0, 8, 13, 21, 26, 34, 39, 47]

colors = ["Red", "Green", "Yellow", "Blue"]
token_radius = 12

class Token:
    def __init__(self, color, home_pos):
        self.color = color
        self.at_home = True
        self.path_index = None
        self.home_index = None
        self.finished = False
        self.pos = home_pos          # current position on the board
        self.start_pos = home_pos    # permanent base slot (used for send_home)
        self.entry = entry_index[color]

    @property
    def position(self):
        """Return a logical position ID for capture checks (-1 = home, >=0 = board index)."""
        if self.at_home:
            return -1
        if self.path_index is not None:
            return self.path_index
        if self.home_index is not None:
            # Give unique IDs for home stretch beyond outer path
            return N + self.home_index  
        return -1


    def can_move(self, steps):
        """Check if token can move by `steps` without mutating state."""
        if self.finished: return False
        if self.at_home: return steps == 6

        if self.path_index is not None:
            steps_to_entry = ((home_entry_index[self.color] - self.path_index) % N) + 1
            steps_needed = steps_to_entry + (HOME_LEN - 1)
        elif self.home_index is not None:
            steps_needed = (HOME_LEN - 1 - self.home_index)
        else:
            return False
        return steps <= steps_needed

    def move(self, steps):
        if not self.can_move(steps):
            return False

        if self.at_home:
            # Enter the board only on rolling 6
            self.at_home = False
            self.path_index = self.entry
            self.pos = path[self.path_index]
            return True

        remaining = steps

        while remaining > 0:
            if self.path_index is not None:
                # still on main ring
                if self.path_index == home_entry_index[self.color]:
                    # entering home stretch
                    self.path_index = None
                    self.home_index = 0
                    self.pos = home_paths[self.color][0]
                else:
                    self.path_index = (self.path_index + 1) % N
                    self.pos = path[self.path_index]
                remaining -= 1

            elif self.home_index is not None:
                # already in home stretch
                self.home_index += 1
                self.pos = home_paths[self.color][self.home_index]
                remaining -= 1

                if self.home_index == HOME_LEN - 1:
                    self.finished = True
                    break

        return True


    def send_home(self):
        """Send token back to its base (home circle)."""
        self.at_home = True
        self.path_index = None
        self.home_index = None
        self.finished = False
        self.pos = self.start_pos  # now this works 





def capture_check(moved_token, all_tokens):
    for t in all_tokens:
        if t is not moved_token:
            # ✅ cannot capture if token is finished
            if t.finished:
                continue
            # ✅ cannot capture if token is in home stretch
            if t.home_index is not None:
                continue
            # ✅ capture if they are on the same square
            if t.pos == moved_token.pos and t.color != moved_token.color:
                t.send_home()



def roll_dice():
    return random.randint(1, 6)

def check_winner(players):
    for color, tokens in players.items():
        if all(t.finished for t in tokens):
            return color
    return None

# Setup players
players = {c: [Token(c, home_coords[c][i]) for i in range(4)] for c in colors}
turn_index = 0
last_roll = None
valid_tokens = []
awaiting_move = False
rolling = True
selectable_tokens = []



clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if rolling:
                rolling = False
                roll = roll_dice()
                last_roll = roll
                player_tokens = [t for t in players[colors[turn_index]]]
                valid_tokens = [t for t in player_tokens if t.can_move(roll)]

                if len(valid_tokens) == 0:
                    turn_index = (turn_index + 1) % len(colors)
                    rolling = True
                    valid_tokens = []
                    awaiting_move = False

                elif len(valid_tokens) == 1:
                    moved = valid_tokens[0]
                    moved.move(roll)
                    capture_check(moved, sum(players.values(), []))
                    if roll != 6:
                        turn_index = (turn_index + 1) % len(colors)
                    rolling = True
                    valid_tokens = []
                    awaiting_move = False

                else:
                    awaiting_move = True
                
                winner = check_winner(players)
                if winner:
                    running = False
                    font = pygame.font.SysFont(None, 72)
                    text = font.render(f"{winner.capitalize()} Wins!", True, (0, 0, 0))
                    screen.blit(text, (200, 300))
                    pygame.display.flip()
                    pygame.time.delay(5000)  # show message for 5 seconds
                    break


        elif event.type == pygame.MOUSEBUTTONDOWN and awaiting_move:
            mx, my = event.pos
            for t in valid_tokens:
                x, y = t.pos
                if (mx - x) ** 2 + (my - y) ** 2 <= 15 ** 2:
                    t.move(last_roll)
                    capture_check(t, sum(players.values(), []))
                    if last_roll != 6:
                        turn_index = (turn_index + 1) % len(colors)
                    valid_tokens = []
                    awaiting_move = False
                    rolling = True
                    break





    screen.fill((255, 255, 255))
    screen.blit(board_img, (0, 0))

    # Draw tokens
    color_map = {"Red": (255, 102, 102), "Green": (0, 200, 0), "Yellow": (255, 255, 0), "Blue": (0, 0, 255)}
    for c in colors:
        for t in players[c]:
            x, y = int(t.pos[0]), int(t.pos[1])
            pygame.draw.circle(screen, color_map[c], (x, y), token_radius)
            if awaiting_move and t in valid_tokens:
                pygame.draw.circle(screen, (0, 0, 0), (x, y), token_radius+3, 2)

    # Dice
    if last_roll:
        screen.blit(dice_imgs[last_roll - 1], (WIDTH // 2 - 30, WIDTH + 20))

    # Show turn
    text = font.render(f"Turn: {colors[turn_index]}", True, (0, 0, 0))
    screen.blit(text, (20, WIDTH + 20))

    if awaiting_move:
        msg = font.render("Click a token to move", True, (0, 0, 0))
        screen.blit(msg, (200, WIDTH + 60))

    pygame.display.flip()
    clock.tick(30)



