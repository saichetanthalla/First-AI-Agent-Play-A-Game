"""
Dangerous Dave - a small 2-level platformer clone.

Requires pygame:  pip install pygame

Controls (Mac keyboard friendly):
    Left  : Left Arrow  or  A
    Right : Right Arrow or  D
    Jump  : Space, Up Arrow, or W
    Quit  : Esc or Cmd+Q
    Restart level on death: R
"""

import sys
import pygame

TILE = 32
COLS = 25
ROWS = 18
WIDTH, HEIGHT = COLS * TILE, ROWS * TILE
FPS = 60

GRAVITY = 0.6
MOVE_SPEED = 4.0
JUMP_SPEED = -12.0

# Colors
SKY        = (92, 148, 252)
BRICK      = (180, 80, 40)
BRICK_DARK = (120, 50, 20)
DIRT       = (120, 80, 40)
GRASS      = (60, 180, 70)
SPIKE      = (220, 220, 230)
GOLD       = (255, 215, 0)
TROPHY     = (255, 120, 200)
DOOR       = (140, 80, 20)
WHITE      = (255, 255, 255)
BLACK      = (0, 0, 0)
SKIN       = (255, 210, 170)
SHIRT      = (220, 40, 40)
PANTS      = (40, 60, 180)

# Tile legend:
# . = empty   # = brick   = = grass-top dirt   d = dirt
# ^ = spikes  $ = gold    T = trophy  D = door (exit)   P = player start
LEVEL_1 = [
    ".........................",
    ".........................",
    ".........................",
    "..........$..............",
    ".........###.............",
    ".........................",
    "....$....................",
    "...###..........$$$......",
    "...............#####.....",
    ".........................",
    "......###................",
    "..P...........^^^.....T.D",
    "=========================",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
]

LEVEL_2 = [
    ".........................",
    "..............$$$........",
    ".............#####.......",
    ".........................",
    "......$..................",
    ".....###.................",
    "................$........",
    ".........^^^...###.......",
    "........######...........",
    "....$....................",
    "...###...................",
    ".........................",
    "..P...^^^.....^^^......TD",
    "=========================",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
    "ddddddddddddddddddddddddd",
]

LEVELS = [LEVEL_1, LEVEL_2]


class Entity:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 22, 30)
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.facing = 1

    def draw(self, surf):
        r = self.rect
        # pants
        pygame.draw.rect(surf, PANTS, (r.x, r.y + 18, r.w, 12))
        # shirt
        pygame.draw.rect(surf, SHIRT, (r.x, r.y + 8, r.w, 12))
        # head
        pygame.draw.rect(surf, SKIN, (r.x + 4, r.y, r.w - 8, 10))
        # eye
        eye_x = r.x + (r.w - 6 if self.facing > 0 else 2)
        pygame.draw.rect(surf, BLACK, (eye_x, r.y + 3, 2, 2))


class Level:
    def __init__(self, grid):
        self.grid = grid
        self.solids = []
        self.spikes = []
        self.gold = []
        self.trophy = None
        self.door = None
        self.player_start = (TILE, (ROWS - 4) * TILE)
        self._parse()

    def _parse(self):
        for ry, row in enumerate(self.grid):
            for cx, ch in enumerate(row):
                x, y = cx * TILE, ry * TILE
                if ch in "#=d":
                    self.solids.append((pygame.Rect(x, y, TILE, TILE), ch))
                elif ch == "^":
                    self.spikes.append(pygame.Rect(x + 4, y + TILE // 2,
                                                   TILE - 8, TILE // 2))
                elif ch == "$":
                    self.gold.append(pygame.Rect(x + 8, y + 8, 16, 16))
                elif ch == "T":
                    self.trophy = pygame.Rect(x + 4, y + 4, 24, 24)
                elif ch == "D":
                    self.door = pygame.Rect(x + 4, y, 24, TILE)
                elif ch == "P":
                    self.player_start = (x, y)

    def draw(self, surf):
        surf.fill(SKY)
        for rect, ch in self.solids:
            if ch == "#":
                pygame.draw.rect(surf, BRICK, rect)
                pygame.draw.rect(surf, BRICK_DARK, rect, 2)
                pygame.draw.line(surf, BRICK_DARK,
                                 (rect.x, rect.y + TILE // 2),
                                 (rect.right, rect.y + TILE // 2))
            elif ch == "=":
                pygame.draw.rect(surf, DIRT, rect)
                pygame.draw.rect(surf, GRASS, (rect.x, rect.y, TILE, 6))
            elif ch == "d":
                pygame.draw.rect(surf, DIRT, rect)
                pygame.draw.rect(surf, BRICK_DARK, rect, 1)
        for sp in self.spikes:
            for i in range(4):
                x = sp.x + i * (sp.w // 4)
                pygame.draw.polygon(surf, SPIKE, [
                    (x, sp.bottom),
                    (x + sp.w // 8, sp.y),
                    (x + sp.w // 4, sp.bottom),
                ])
        for g in self.gold:
            pygame.draw.rect(surf, GOLD, g)
            pygame.draw.rect(surf, BLACK, g, 1)
        if self.trophy:
            pygame.draw.rect(surf, TROPHY, self.trophy)
            pygame.draw.rect(surf, GOLD, self.trophy, 2)
        if self.door:
            pygame.draw.rect(surf, DOOR, self.door)
            pygame.draw.rect(surf, BLACK, self.door, 2)
            pygame.draw.circle(surf, GOLD,
                               (self.door.right - 6, self.door.centery), 2)


def move_and_collide(rect, vx, vy, solids):
    on_ground = False
    rect.x += int(round(vx))
    for s, _ in solids:
        if rect.colliderect(s):
            if vx > 0:
                rect.right = s.left
            elif vx < 0:
                rect.left = s.right
    rect.y += int(round(vy))
    for s, _ in solids:
        if rect.colliderect(s):
            if vy > 0:
                rect.bottom = s.top
                on_ground = True
                vy = 0
            elif vy < 0:
                rect.top = s.bottom
                vy = 0
    return vy, on_ground


def run():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dangerous Dave")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("menlo", 18, bold=True)
    big = pygame.font.SysFont("menlo", 42, bold=True)

    level_idx = 0
    level = Level(LEVELS[level_idx])
    player = Player(*level.player_start)
    score = 0
    has_trophy = False
    message = ""
    msg_timer = 0
    game_over = False
    won = False

    def reset_level():
        nonlocal level, player, has_trophy
        level = Level(LEVELS[level_idx])
        player = Player(*level.player_start)
        has_trophy = False

    while True:
        dt = clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if e.key == pygame.K_q and (e.mod & pygame.KMOD_META):
                    pygame.quit(); sys.exit()
                if e.key == pygame.K_r:
                    if won or game_over:
                        level_idx = 0
                        score = 0
                        won = False
                        game_over = False
                    reset_level()
                if e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if player.on_ground and not (won or game_over):
                        player.vy = JUMP_SPEED

        if not (won or game_over):
            keys = pygame.key.get_pressed()
            player.vx = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.vx = -MOVE_SPEED
                player.facing = -1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.vx = MOVE_SPEED
                player.facing = 1

            player.vy += GRAVITY
            if player.vy > 16:
                player.vy = 16

            player.vy, player.on_ground = move_and_collide(
                player.rect, player.vx, player.vy, level.solids)

            # fall off world
            if player.rect.top > HEIGHT:
                reset_level()

            # spikes
            for sp in level.spikes:
                if player.rect.colliderect(sp):
                    message = "Ouch! Press R to retry"
                    msg_timer = 60
                    reset_level()
                    break

            # gold
            remaining = []
            for g in level.gold:
                if player.rect.colliderect(g):
                    score += 100
                else:
                    remaining.append(g)
            level.gold = remaining

            # trophy
            if level.trophy and player.rect.colliderect(level.trophy):
                has_trophy = True
                score += 1000
                level.trophy = None
                message = "Trophy! Head to the door"
                msg_timer = 120

            # door
            if has_trophy and level.door and player.rect.colliderect(level.door):
                if level_idx + 1 < len(LEVELS):
                    level_idx += 1
                    reset_level()
                    message = f"Level {level_idx + 1}"
                    msg_timer = 120
                else:
                    won = True

        # draw
        level.draw(screen)
        player.draw(screen)

        hud = font.render(
            f"Score: {score}   Level: {level_idx + 1}/{len(LEVELS)}"
            f"   Trophy: {'YES' if has_trophy else 'no'}",
            True, WHITE)
        screen.blit(hud, (8, 6))

        if msg_timer > 0 and message:
            msg = font.render(message, True, WHITE)
            screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 30))
            msg_timer -= 1

        if won:
            t = big.render("YOU WIN!", True, WHITE)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2, HEIGHT // 2 - 30))
            t2 = font.render("Press R to restart, Esc to quit", True, WHITE)
            screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.flip()


if __name__ == "__main__":
    run()
