import pygame
import sys
import math
import array

MIN_N = 4
MAX_N = 12
DEFAULT_N = 8

BOARD_PIXELS = 480
PANEL_WIDTH = 260
WINDOW_HEIGHT = 520
FPS = 60

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
TRY_COLOR = (255, 241, 118)
PLACE_COLOR = (129, 199, 132)
REJECT_COLOR = (229, 115, 115)
TEXT_COLOR = (30, 30, 30)
PANEL_BG = (245, 245, 245)
BUTTON_BG = (66, 133, 244)
BUTTON_HOVER = (25, 103, 210)
BUTTON_TEXT = (255, 255, 255)

QUEEN_CHAR = "\u265B"

def make_tone(frequency, duration=0.05, volume=0.25, sample_rate=44100):
    """Create a pygame Sound object that is a pure sine-wave beep."""
    n_samples = int(sample_rate * duration)
    buf = array.array("h")
    for i in range(n_samples):
        t = i / sample_rate
        wave = math.sin(2 * math.pi * frequency * t)
        sample = int(wave * volume * 32767)
        buf.append(sample)
    return pygame.mixer.Sound(buffer=buf.tobytes())

def init_sound():
    """Try to set up audio; if there's no sound device, disable sound gracefully."""
    try:
        pygame.mixer.pre_init(44100, -16, 1, 256)
        pygame.mixer.init()
        sounds = {
            "try": make_tone(440, 0.02, 0.15),
            "place": make_tone(660, 0.06, 0.3),
            "reject": make_tone(220, 0.05, 0.25),
            "solution": make_tone(880, 0.25, 0.35),
        }
        return sounds, True
    except pygame.error:
        return {}, False

def is_safe(board, row, col):
    """Return True if placing a queen at (row, col) is not attacked
    by any queen already placed in rows 0..row-1."""
    for r in range(row):
        c = board[r]
        if c == col:
            return False
        if abs(c - col) == abs(r - row):
            return False
    return True

def solve_generator(n):
    """Backtracking N-Queens solver written as a generator so a caller
    can step through it one decision at a time and animate it."""
    board = [-1] * n

    def backtrack(row):
        if row == n:
            yield ("solution", board.copy())
            return
        for col in range(n):
            yield ("try", row, col)
            if is_safe(board, row, col):
                board[row] = col
                yield ("place", row, col)
                yield from backtrack(row + 1)
                board[row] = -1
                yield ("remove", row, col)
            else:
                yield ("reject", row, col)

    yield from backtrack(0)

class Button:
    def __init__(self, rect, label):
        self.rect = pygame.Rect(rect)
        self.label = label

    def draw(self, surface, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        color = BUTTON_HOVER if hovered else BUTTON_BG
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        text_surf = font.render(self.label, True, BUTTON_TEXT)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def clicked(self, pos):
        return self.rect.collidepoint(pos)

class NQueensApp:
    def __init__(self):
        pygame.init()
        self.sounds, self.sound_enabled = init_sound()
        self.n = DEFAULT_N
        self.font = pygame.font.SysFont("segoeui", 20)
        self.big_font = pygame.font.SysFont("segoeui", 26)
        self.clock = pygame.time.Clock()
        self.speed_ms = 120
        self.running_animation = False
        self.status_text = "Ready."
        self._rebuild_window()
        self._build_buttons()

    def _rebuild_window(self):
        window_w = BOARD_PIXELS + PANEL_WIDTH
        self.screen = pygame.display.set_mode((window_w, WINDOW_HEIGHT))
        pygame.display.set_caption(f"{self.n}-Queens Backtracking Visualizer")
        self.cell = BOARD_PIXELS // self.n
        self.reset_search()

    def reset_search(self):
        self.gen = solve_generator(self.n)
        self.board = [-1] * self.n
        self.highlight = None
        self.nodes_visited = 0
        self.current_depth = 0
        self.solutions_found = 0
        self.finished = False
        self.running_animation = False
        self.status_text = "Ready."

    def _build_buttons(self):
        panel_x = BOARD_PIXELS + 20
        self.btn_start = Button((panel_x, 20, 220, 40), "Start / Resume")
        self.btn_pause = Button((panel_x, 70, 220, 40), "Pause")
        self.btn_step = Button((panel_x, 120, 220, 40), "Step Once")
        self.btn_next_sol = Button((panel_x, 170, 220, 40), "Next Solution")
        self.btn_reset = Button((panel_x, 220, 220, 40), "Reset")
        self.btn_minus = Button((panel_x, 320, 40, 40), "-")
        self.btn_plus = Button((panel_x + 180, 320, 40, 40), "+")
        self.btn_speed_up = Button((panel_x, 420, 105, 35), "Faster")
        self.btn_speed_down = Button((panel_x + 115, 420, 105, 35), "Slower")

    def _apply_event(self, event, animate):
        """Update board/counters/highlight based on one generator event.
        Only plays sound and sets a highlight when 'animate' is True,
        so fast-forwarding stays silent and doesn't flicker highlights."""
        kind = event[0]
        if kind == "solution":
            self.solutions_found += 1
            if animate:
                self.highlight = None
                self.status_text = f"Solution #{self.solutions_found} found!"
                self._play("solution")
            return

        _, row, col = event
        self.current_depth = row
        if kind == "try":
            self.nodes_visited += 1
            if animate:
                self.highlight = (row, col, TRY_COLOR)
                self.status_text = f"Trying row {row}, col {col}..."
                self._play("try")
        elif kind == "place":
            self.board[row] = col
            if animate:
                self.highlight = (row, col, PLACE_COLOR)
                self.status_text = f"Placed queen at row {row}, col {col}."
                self._play("place")
        elif kind == "reject":
            if animate:
                self.highlight = (row, col, REJECT_COLOR)
                self.status_text = f"Row {row}, col {col} attacked — rejected."
                self._play("reject")
        elif kind == "remove":
            self.board[row] = -1
            if animate:
                self.highlight = (row, col, REJECT_COLOR)
                self.status_text = f"Backtracking: removing queen from row {row}."
                self._play("reject")

    def _play(self, name):
        if self.sound_enabled:
            self.sounds[name].play()

    def step_once(self):
        if self.finished:
            return
        try:
            event = next(self.gen)
            self._apply_event(event, animate=True)
        except StopIteration:
            self.finished = True
            self.running_animation = False
            self.highlight = None
            self.status_text = f"Done. {self.solutions_found} solution(s) total."

    def jump_to_next_solution(self):
        """Fast-forward through the generator (no per-step animation)
        until we hit the next solution or the search finishes."""
        if self.finished:
            return
        self.running_animation = False
        while True:
            try:
                event = next(self.gen)
            except StopIteration:
                self.finished = True
                self.status_text = f"Done. {self.solutions_found} solution(s) total."
                break
            self._apply_event(event, animate=False)
            if event[0] == "solution":
                self.status_text = f"Jumped to solution #{self.solutions_found}."
                self._play("solution")
                break

    def change_n(self, delta):
        new_n = self.n + delta
        if MIN_N <= new_n <= MAX_N:
            self.n = new_n
            self._rebuild_window()

    def draw(self):
        self.screen.fill(PANEL_BG)
        self._draw_board()
        self._draw_panel()
        pygame.display.flip()

    def _draw_board(self):
        for row in range(self.n):
            for col in range(self.n):
                x0 = col * self.cell
                y0 = row * self.cell
                color = LIGHT if (row + col) % 2 == 0 else DARK
                if self.highlight and self.highlight[0] == row and self.highlight[1] == col:
                    color = self.highlight[2]
                rect = pygame.Rect(x0, y0, self.cell, self.cell)
                pygame.draw.rect(self.screen, color, rect)
        for row in range(self.n):
            col = self.board[row]
            if col != -1:
                cx = col * self.cell + self.cell // 2
                cy = row * self.cell + self.cell // 2
                font = pygame.font.SysFont("segoeuisymbol", int(self.cell * 0.6))
                glyph = font.render(QUEEN_CHAR, True, TEXT_COLOR)
                glyph_rect = glyph.get_rect(center=(cx, cy))
                self.screen.blit(glyph, glyph_rect)

    def _draw_panel(self):
        mouse_pos = pygame.mouse.get_pos()
        panel_rect = pygame.Rect(BOARD_PIXELS, 0, PANEL_WIDTH, WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, PANEL_BG, panel_rect)

        for btn in (self.btn_start, self.btn_pause, self.btn_step,
                    self.btn_next_sol, self.btn_reset):
            btn.draw(self.screen, self.font, mouse_pos)

        n_label = self.big_font.render(f"N = {self.n}", True, TEXT_COLOR)
        self.screen.blit(n_label, (BOARD_PIXELS + 90, 320))
        self.btn_minus.draw(self.screen, self.font, mouse_pos)
        self.btn_plus.draw(self.screen, self.font, mouse_pos)

        speed_label = self.font.render(f"Delay: {self.speed_ms} ms", True, TEXT_COLOR)
        self.screen.blit(speed_label, (BOARD_PIXELS + 20, 390))
        self.btn_speed_up.draw(self.screen, self.font, mouse_pos)
        self.btn_speed_down.draw(self.screen, self.font, mouse_pos)

        stats_lines = [
            f"Nodes visited: {self.nodes_visited}",
            f"Current depth: {self.current_depth}",
            f"Solutions found: {self.solutions_found}",
        ]
        for i, line in enumerate(stats_lines):
            surf = self.font.render(line, True, TEXT_COLOR)
            self.screen.blit(surf, (BOARD_PIXELS + 20, 460 + i * 24))

        status_surf = self.font.render(self.status_text, True, TEXT_COLOR)
        status_rect = pygame.Rect(0, BOARD_PIXELS, BOARD_PIXELS, WINDOW_HEIGHT - BOARD_PIXELS)
        self.screen.blit(status_surf, (10, BOARD_PIXELS + 8))

    def handle_click(self, pos):
        if self.btn_start.clicked(pos):
            if not self.finished:
                self.running_animation = True
                self.status_text = "Running..."
        elif self.btn_pause.clicked(pos):
            self.running_animation = False
            self.status_text = "Paused."
        elif self.btn_step.clicked(pos):
            self.running_animation = False
            self.step_once()
        elif self.btn_next_sol.clicked(pos):
            self.jump_to_next_solution()
        elif self.btn_reset.clicked(pos):
            self.reset_search()
        elif self.btn_minus.clicked(pos):
            self.change_n(-1)
        elif self.btn_plus.clicked(pos):
            self.change_n(1)
        elif self.btn_speed_up.clicked(pos):
            self.speed_ms = max(10, self.speed_ms - 20)
        elif self.btn_speed_down.clicked(pos):
            self.speed_ms = min(500, self.speed_ms + 20)

    def run(self):
        last_step_time = 0
        while True:
            now = pygame.time.get_ticks()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)

            if self.running_animation and not self.finished:
                if now - last_step_time >= self.speed_ms:
                    self.step_once()
                    last_step_time = now

            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    app = NQueensApp()
    app.run()