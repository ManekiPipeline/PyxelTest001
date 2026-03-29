import pyxel
import math
import random

class Paddle:
    def __init__(self):
        self.w = 30
        self.h = 4
        self.x = (pyxel.width - self.w) / 2
        self.y = pyxel.height - 10
        self.speed = 3

    def update(self):
        if pyxel.btn(pyxel.KEY_LEFT):
            self.x -= self.speed
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.x += self.speed
        self.x = max(0, min(self.x, pyxel.width - self.w))

    def draw(self):
        pyxel.rect(self.x, self.y, self.w, self.h, 11)

class Ball:
    def __init__(self):
        self.r = 2
        self.x = pyxel.width / 2
        self.y = pyxel.height / 2 + 10
        self.speed = 1.0
        angle = math.radians(60 if random.choice([True, False]) else 120)
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed

    def update(self):
        self.x += self.vx
        self.y += self.vy

        if self.x - self.r < 0 or self.x + self.r > pyxel.width:
            self.vx = -self.vx
            self.x = max(self.r, min(self.x, pyxel.width - self.r))
        if self.y - self.r < 0:
            self.vy = -self.vy
            self.y = self.r

    def draw(self):
        pyxel.circ(self.x, self.y, self.r, 9)

class Block:
    def __init__(self, x, y, hp=1):
        self.x = x
        self.y = y
        self.w = 20
        self.h = 8
        self.hp = hp
        self.color = 8 if hp == 2 else 10
        self.is_alive = True

    def draw(self):
        if self.is_alive:
            pyxel.rect(self.x, self.y, self.w, self.h, self.color)
            pyxel.rectb(self.x, self.y, self.w, self.h, 0)

def rect_intersects_circle(rx, ry, rw, rh, cx, cy, cr):
    closest_x = max(rx, min(cx, rx + rw))
    closest_y = max(ry, min(cy, ry + rh))
    dx = cx - closest_x
    dy = cy - closest_y
    return (dx ** 2 + dy ** 2) < (cr ** 2)

class App:
    def __init__(self):
        pyxel.init(160, 120, title="Pyxel Test 001")
        pyxel.mouse(True)
        self.state = "TITLE"
        self.menu_items = ["Block Breaker", "Life Game", "Quit"]
        self.menu_index = 0
        self.reset_breakout()
        self.reset_life()
        pyxel.run(self.update, self.draw)

    def reset_breakout(self):
        self.paddle = Paddle()
        self.ball = Ball()
        self.blocks = []
        rows = 4
        cols = 6
        spacing_x = 22
        spacing_y = 10
        start_x = (pyxel.width - (cols * 20 + (cols - 1) * (spacing_x - 20))) / 2
        start_y = 15
        for r in range(rows):
            block_hp = 2 if r < 2 else 1
            for c in range(cols):
                bx = start_x + c * spacing_x
                by = start_y + r * spacing_y
                self.blocks.append(Block(bx, by, hp=block_hp))
        self.score = 0
        self.breakout_over = False
        self.breakout_clear = False
        self.breakout_started = False

    def reset_life(self):
        self.life_grid = [[0]*30 for _ in range(30)]
        self.life_speed = 1
        self.life_paused = False

    def spawn_life_pattern(self, pattern):
        if pattern == 'random':
            for r in range(30):
                for c in range(30):
                    # 全て上書きせず、空のマス(0)に対してのみ7.5%の確率で餌(1)を追加配置する
                    if self.life_grid[r][c] == 0 and random.random() < 0.075:
                        self.life_grid[r][c] = 1
            return
            
        cx, cy = 15, 15
        pts = []
        if pattern == 'glider':
            pts = [(0, -1), (1, 0), (-1, 1), (0, 1), (1, 1)]
        elif pattern == 'blinker':
            pts = [(-1, 0), (0, 0), (1, 0)]
        elif pattern == 'toad':
            pts = [(0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1)]
        elif pattern == 'beacon':
            pts = [(-1,-1), (0,-1), (-1,0), (0,0), (1,1), (2,1), (1,2), (2,2)]
            
        for dx, dy in pts:
            x, y = cx + dx, cy + dy
            if 0 <= x < 30 and 0 <= y < 30:
                self.life_grid[y][x] = 2

    def update(self):
        if self.state == "TITLE":
            self.update_title()
        elif self.state == "PLAY_BREAKOUT":
            self.update_breakout()
        elif self.state == "PLAY_LIFE":
            self.update_life()

    def update_title(self):
        if pyxel.btnp(pyxel.KEY_UP):
            self.menu_index = (self.menu_index - 1) % len(self.menu_items)
        elif pyxel.btnp(pyxel.KEY_DOWN):
            self.menu_index = (self.menu_index + 1) % len(self.menu_items)
            
        if pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_RETURN):
            if self.menu_index == 0:
                self.reset_breakout()
                self.state = "PLAY_BREAKOUT"
            elif self.menu_index == 1:
                self.reset_life()
                self.state = "PLAY_LIFE"
            elif self.menu_index == 2:
                pyxel.quit()

    def update_breakout(self):
        if pyxel.btnp(pyxel.KEY_Q):
            self.state = "TITLE"
            return
            
        if pyxel.btnp(pyxel.KEY_R):
            self.reset_breakout()

        background_wait = self.breakout_over or self.breakout_clear
        if background_wait:
            return

        if not self.breakout_started:
            if pyxel.btnp(pyxel.KEY_SPACE):
                self.breakout_started = True
            return

        self.paddle.update()
        self.ball.update()

        if rect_intersects_circle(self.paddle.x, self.paddle.y, self.paddle.w, self.paddle.h, self.ball.x, self.ball.y, self.ball.r):
            if self.ball.vy > 0:
                self.ball.vy = -self.ball.vy
                hit_pos = (self.ball.x - self.paddle.x) / self.paddle.w
                new_vx = (hit_pos - 0.5) * 5
                
                if abs(self.ball.vx - new_vx) < 1.0:
                    self.ball.vx *= 1.1
                    self.ball.vy *= 1.1
                else:
                    self.ball.vx = new_vx
                
                current_speed = math.hypot(self.ball.vx, self.ball.vy)
                if current_speed < 1.5:
                    scale = 1.5 / current_speed
                    self.ball.vx *= scale
                    self.ball.vy *= scale

        for b in self.blocks:
            if b.is_alive:
                if rect_intersects_circle(b.x, b.y, b.w, b.h, self.ball.x, self.ball.y, self.ball.r):
                    b.hp -= 1
                    self.ball.vy = -self.ball.vy
                    
                    current_speed = math.hypot(self.ball.vx, self.ball.vy)
                    if current_speed < 1.5:
                        scale = 1.5 / current_speed
                        self.ball.vx *= scale
                        self.ball.vy *= scale
                        
                    if b.hp <= 0:
                        b.is_alive = False
                        self.score += 10
                    else:
                        b.color = 10
                        self.score += 5
                    break 

        if self.ball.y + self.ball.r > pyxel.height:
            self.breakout_over = True

        if all(not b.is_alive for b in self.blocks):
            self.breakout_clear = True

    def update_life(self):
        if pyxel.btnp(pyxel.KEY_Q):
            self.state = "TITLE"
            return

        if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            mx, my = pyxel.mouse_x, pyxel.mouse_y
            if mx < 120 and my < 120:
                c = mx // 4
                r = my // 4
                self.life_grid[r][c] = 2 if self.life_grid[r][c] != 2 else 0
            else:
                if 125 <= mx <= 135 and 10 <= my <= 20: 
                    self.life_speed = max(1, self.life_speed // 2) # Slower
                if 145 <= mx <= 155 and 10 <= my <= 20: 
                    self.life_speed = min(16, self.life_speed * 2) # Faster
                if 135 <= mx <= 145 and 25 <= my <= 35: 
                    self.life_paused = not self.life_paused        # Play/Pause
                if 135 <= mx <= 145 and 40 <= my <= 50: 
                    self.reset_life()                              # Reset
                
                if 135 <= mx <= 145 and 60 <= my <= 70: self.spawn_life_pattern('glider')  # UP
                if 125 <= mx <= 135 and 70 <= my <= 80: self.spawn_life_pattern('toad')    # LEFT
                if 145 <= mx <= 155 and 70 <= my <= 80: self.spawn_life_pattern('beacon')  # RIGHT
                if 135 <= mx <= 145 and 80 <= my <= 90: self.spawn_life_pattern('blinker') # DOWN
                
                # Random Button
                if 125 <= mx <= 145 and 95 <= my <= 105: self.spawn_life_pattern('random')

        if not self.life_paused:
            frames_to_wait = max(1, 32 // self.life_speed)
            if pyxel.frame_count % frames_to_wait == 0:
                new_grid = [[0]*30 for _ in range(30)]
                for r in range(30):
                    for c in range(30):
                        baits = 0
                        chars = 0
                        for dr in [-1, 0, 1]:
                            for dc in [-1, 0, 1]:
                                if dr == 0 and dc == 0: continue
                                nr = (r + dr) % 30
                                nc = (c + dc) % 30
                                val = self.life_grid[nr][nc]
                                if val == 1: baits += 1
                                elif val == 2: chars += 1
                        
                        val = self.life_grid[r][c]
                        if val == 2 or chars > 0:
                            liv = baits + chars
                            if val > 0:
                                if liv in [2, 3]: new_grid[r][c] = 2
                                else: new_grid[r][c] = 0
                            else:
                                if liv == 3: new_grid[r][c] = 2
                                else: new_grid[r][c] = 0
                        else:
                            new_grid[r][c] = val
                self.life_grid = new_grid

    def draw(self):
        pyxel.cls(0)
        if self.state == "TITLE":
            self.draw_title()
        elif self.state == "PLAY_BREAKOUT":
            self.draw_breakout()
        elif self.state == "PLAY_LIFE":
            self.draw_life()

    def draw_title(self):
        title_str = "Pyxel Test 001"
        title_w = len(title_str) * pyxel.FONT_WIDTH
        x = (pyxel.width - title_w) / 2
        
        pyxel.text(x + 1, 36, title_str, 1)
        title_color = 10 if pyxel.frame_count % 30 < 15 else 9
        pyxel.text(x, 35, title_str, title_color)

        for i, item in enumerate(self.menu_items):
            color = 7 if i == self.menu_index else 5
            prefix = "> " if i == self.menu_index else "  "
            item_str = prefix + item
            item_w = len(item_str) * pyxel.FONT_WIDTH
            menu_x = (pyxel.width - item_w) / 2
            pyxel.text(menu_x, 70 + i * 15, item_str, color)

    def draw_breakout(self):
        for b in self.blocks:
            b.draw()
        self.paddle.draw()
        self.ball.draw()
        
        pyxel.text(5, 5, f"SCORE: {self.score}", 7)
        pyxel.text(60, 5, "Q:Title R:Reset", 6)

        if not self.breakout_started and not self.breakout_over and not self.breakout_clear:
            msg = "PRESS SPACE TO START"
            w = len(msg) * pyxel.FONT_WIDTH
            pyxel.text((pyxel.width - w)/2, pyxel.height / 2 + 10, msg, pyxel.frame_count % 16)

        if self.breakout_over:
            msg = "GAME OVER"
            w = len(msg) * pyxel.FONT_WIDTH
            pyxel.text((pyxel.width - w)/2, pyxel.height / 2, msg, 8)
        elif self.breakout_clear:
            msg = "GAME CLEAR"
            w = len(msg) * pyxel.FONT_WIDTH
            pyxel.text((pyxel.width - w)/2, pyxel.height / 2, msg, 11)

    def draw_life(self):
        for r in range(30):
            for c in range(30):
                val = self.life_grid[r][c]
                if val == 1:
                    pyxel.rect(c*4, r*4, 3, 3, 11)
                elif val == 2:
                    pyxel.rect(c*4, r*4, 3, 3, 8)
        
        pyxel.rect(120, 0, 40, 120, 1)
        
        # Slower (-)
        pyxel.rect(125, 10, 10, 10, 5)
        pyxel.text(128, 13, "-", 7)
        # Faster (+)
        pyxel.rect(145, 10, 10, 10, 5)
        pyxel.text(148, 13, "+", 7)
        
        pyxel.text(136, 13, f"x{self.life_speed}", 7)
        
        # Play/Pause
        pyxel.rect(135, 25, 10, 10, 5)
        pyxel.text(138, 28, "||" if not self.life_paused else ">", 7)
        
        # Reset
        pyxel.rect(135, 40, 10, 10, 5)
        pyxel.text(138, 43, "R", 7)
        
        # D-Pad Patterns
        pyxel.rect(135, 60, 10, 10, 6) # UP glidar
        pyxel.rect(125, 70, 10, 10, 6) # LEFT toad
        pyxel.rect(145, 70, 10, 10, 6) # RIGHT beacon
        pyxel.rect(135, 80, 10, 10, 6) # DOWN blinker
        
        # Random
        pyxel.rect(125, 95, 20, 10, 5)
        pyxel.text(128, 98, "rnd", 7)
        
        pyxel.text(122, 110, "Q:Quit", 6)

App()
