# -*- coding: utf-8 -*-
import pygame
import random
import sys
import platform

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BLOCK_SIZE = 20
SPEED = 15

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
DARK_GREEN = (0, 150, 0)
GRAY = (50, 50, 50)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("贪吃蛇游戏")

clock = pygame.time.Clock()

def get_chinese_fonts():
    system = platform.system()
    
    font_candidates = []
    
    if system == 'Windows':
        font_candidates = [
            'microsoftyahei',
            'simhei',
            'simsun',
            'msyh',
        ]
    elif system == 'Darwin':
        font_candidates = [
            'pingfang',
            'hiraganamarugothic',
            'hiraginosans',
            'applecolorchinese',
        ]
    else:
        font_candidates = [
            'wqy-microhei',
            'wqy-microheimono',
            'wqy-zenhei',
            'notosanscjksc',
            'notosansmonocjksc',
            'dejavusans',
            'dejavusansmono',
            'ubuntumono',
        ]
    
    font_candidates.append('arial')
    font_candidates.append(None)
    
    return font_candidates

def find_best_font(size):
    font_candidates = get_chinese_fonts()
    
    for font_name in font_candidates:
        try:
            if font_name is None:
                font = pygame.font.Font(None, size)
            else:
                font = pygame.font.SysFont(font_name, size)
            
            test_surface = font.render("测试中文", True, WHITE)
            if test_surface.get_width() > 0:
                print(f"使用字体: {font_name if font_name else '默认字体'}")
                return font
        except Exception:
            continue
    
    return pygame.font.Font(None, size)

font = find_best_font(35)
small_font = find_best_font(25)

class GameState:
    START = "start"
    PLAYING = "playing"
    GAME_OVER = "game_over"

class Snake:
    def __init__(self):
        self.body = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)]
        self.body_set = set(self.body)
        self.direction = (BLOCK_SIZE, 0)
        self.grow = False
        self.score = 0
        self.next_direction = None
        self.prev_tail = None

    def move(self):
        if self.next_direction is not None:
            dir_x, dir_y = self.direction
            new_dir_x, new_dir_y = self.next_direction
            if (dir_x + new_dir_x != 0) or (dir_y + new_dir_y != 0):
                self.direction = self.next_direction
            self.next_direction = None

        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        
        self.prev_tail = self.body[-1] if not self.grow else None
        
        new_body = [new_head] + self.body
        
        if not self.grow:
            tail = new_body.pop()
            self.body_set.discard(tail)
        else:
            self.grow = False
        
        self.body = new_body
        self.body_set.add(new_head)

    def change_direction(self, new_direction):
        self.next_direction = new_direction

    def grow_snake(self):
        self.grow = True
        self.score += 10

    def check_collision(self):
        head_x, head_y = self.body[0]
        
        if head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 40 or head_y >= SCREEN_HEIGHT:
            return True
        
        if len(self.body) != len(self.body_set):
            return True
        
        return False

    def get_dirty_rects(self):
        dirty_rects = []
        
        head_x, head_y = self.body[0]
        dirty_rects.append(pygame.Rect(head_x, head_y, BLOCK_SIZE, BLOCK_SIZE))
        
        if len(self.body) > 1:
            neck_x, neck_y = self.body[1]
            dirty_rects.append(pygame.Rect(neck_x, neck_y, BLOCK_SIZE, BLOCK_SIZE))
        
        if self.prev_tail is not None:
            tail_x, tail_y = self.prev_tail
            dirty_rects.append(pygame.Rect(tail_x, tail_y, BLOCK_SIZE, BLOCK_SIZE))
        
        if self.grow and len(self.body) > 1:
            new_tail_x, new_tail_y = self.body[-1]
            dirty_rects.append(pygame.Rect(new_tail_x, new_tail_y, BLOCK_SIZE, BLOCK_SIZE))
        
        return dirty_rects

    def draw(self):
        for i, segment in enumerate(self.body):
            x, y = segment
            if i == 0:
                pygame.draw.rect(screen, DARK_GREEN, [x, y, BLOCK_SIZE, BLOCK_SIZE])
            else:
                pygame.draw.rect(screen, GREEN, [x, y, BLOCK_SIZE, BLOCK_SIZE])
            pygame.draw.rect(screen, BLACK, [x, y, BLOCK_SIZE, BLOCK_SIZE], 1)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.prev_position = None
        self.generate()

    def generate(self):
        self.prev_position = self.position
        x = random.randrange(0, SCREEN_WIDTH - BLOCK_SIZE, BLOCK_SIZE)
        y = random.randrange(40, SCREEN_HEIGHT - BLOCK_SIZE, BLOCK_SIZE)
        self.position = (x, y)

    def check_position(self, snake_body):
        while self.position in snake_body:
            self.generate()

    def get_dirty_rects(self):
        dirty_rects = []
        if self.prev_position:
            x, y = self.prev_position
            dirty_rects.append(pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE))
        x, y = self.position
        dirty_rects.append(pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE))
        return dirty_rects

    def draw(self):
        x, y = self.position
        pygame.draw.rect(screen, RED, [x, y, BLOCK_SIZE, BLOCK_SIZE])
        pygame.draw.rect(screen, BLACK, [x, y, BLOCK_SIZE, BLOCK_SIZE], 1)

class Button:
    def __init__(self, text, font, color, x, y):
        self.text = text
        self.font = font
        self.color = color
        self.x = x
        self.y = y
        self.update_position()

    def update_position(self):
        self.text_surface = self.font.render(self.text, True, self.color)
        self.rect = self.text_surface.get_rect()
        self.rect.center = (self.x, self.y)

    def draw(self, surface):
        surface.blit(self.text_surface, self.rect)

    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.state = GameState.START
        self.high_score = 0
        self.create_buttons()
        self.prev_score = 0
        self.prev_high_score = 0
        self.game_playing_initialized = False

    def create_buttons(self):
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        
        self.start_button = Button(
            "点击开始游戏",
            font,
            WHITE,
            center_x,
            center_y
        )
        
        self.restart_button = Button(
            "点击重新开始",
            font,
            WHITE,
            center_x,
            center_y + 80
        )

    def reset(self):
        self.snake = Snake()
        self.food = Food()
        self.state = GameState.START
        self.prev_score = 0
        self.game_playing_initialized = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.START:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction((0, -BLOCK_SIZE))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction((0, BLOCK_SIZE))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction((-BLOCK_SIZE, 0))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction((BLOCK_SIZE, 0))
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.reset()
                        self.state = GameState.PLAYING
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    if self.state == GameState.START:
                        if self.start_button.is_clicked(mouse_pos):
                            self.state = GameState.PLAYING
                    
                    elif self.state == GameState.GAME_OVER:
                        if self.restart_button.is_clicked(mouse_pos):
                            self.reset()
                            self.state = GameState.PLAYING

    def update(self):
        if self.state == GameState.PLAYING:
            self.snake.move()
            
            if self.snake.body[0] == self.food.position:
                self.snake.grow_snake()
                self.food.generate()
                self.food.check_position(self.snake.body)
            
            if self.snake.check_collision():
                self.state = GameState.GAME_OVER
                if self.snake.score > self.high_score:
                    self.high_score = self.snake.score

    def draw_grid(self):
        for x in range(0, SCREEN_WIDTH, BLOCK_SIZE):
            pygame.draw.line(screen, GRAY, (x, 40), (x, SCREEN_HEIGHT), 1)
        for y in range(40, SCREEN_HEIGHT, BLOCK_SIZE):
            pygame.draw.line(screen, GRAY, (0, y), (SCREEN_WIDTH, y), 1)

    def draw_score(self):
        score_text = font.render(f"得分: {self.snake.score}", True, WHITE)
        high_score_text = small_font.render(f"最高分: {self.high_score}", True, WHITE)
        screen.blit(score_text, (10, 5))
        screen.blit(high_score_text, (SCREEN_WIDTH - high_score_text.get_width() - 10, 10))

    def draw_start_screen(self):
        screen.fill(BLACK)
        title_text = font.render("贪吃蛇游戏", True, GREEN)
        
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        self.start_button.draw(screen)
        
        instructions = small_font.render("方向键: 移动 | 空格键: 开始", True, WHITE)
        screen.blit(instructions, (SCREEN_WIDTH // 2 - instructions.get_width() // 2, SCREEN_HEIGHT // 2 + 80))

    def draw_game_over_screen(self):
        screen.fill(BLACK)
        game_over_text = font.render("游戏结束", True, RED)
        final_score = small_font.render(f"最终得分: {self.snake.score}", True, WHITE)
        high_score_text = small_font.render(f"最高分: {self.high_score}", True, WHITE)
        
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(final_score, (SCREEN_WIDTH // 2 - final_score.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        screen.blit(high_score_text, (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, SCREEN_HEIGHT // 2))
        
        self.restart_button.draw(screen)
        
        restart_instruction = small_font.render("或按 空格键 重新开始", True, WHITE)
        screen.blit(restart_instruction, (SCREEN_WIDTH // 2 - restart_instruction.get_width() // 2, SCREEN_HEIGHT // 2 + 140))

    def draw(self):
        dirty_rects = []
        
        if self.state == GameState.START:
            self.draw_start_screen()
            pygame.display.update()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over_screen()
            pygame.display.update()
        else:
            if not self.game_playing_initialized:
                screen.fill(BLACK)
                pygame.draw.rect(screen, GRAY, [0, 0, SCREEN_WIDTH, 40])
                self.draw_grid()
                self.snake.draw()
                self.food.draw()
                self.draw_score()
                pygame.display.update()
                self.game_playing_initialized = True
                self.prev_score = self.snake.score
                self.prev_high_score = self.high_score
            else:
                snake_dirty = self.snake.get_dirty_rects()
                food_dirty = self.food.get_dirty_rects()
                
                all_dirty = snake_dirty + food_dirty
                
                for rect in all_dirty:
                    expanded_rect = rect.inflate(2, 2)
                    if expanded_rect.y >= 40:
                        pygame.draw.rect(screen, BLACK, expanded_rect)
                        
                        left = expanded_rect.left
                        right = expanded_rect.right
                        top = expanded_rect.top
                        bottom = expanded_rect.bottom
                        
                        if top < 40 and bottom > 40:
                            pygame.draw.rect(screen, GRAY, [left, 0, right - left, 40])
                        
                        for x in range(left, right + 1, BLOCK_SIZE):
                            if x % BLOCK_SIZE == 0 and top < SCREEN_HEIGHT:
                                line_top = max(top, 40)
                                line_bottom = min(bottom, SCREEN_HEIGHT)
                                if line_top < line_bottom:
                                    pygame.draw.line(screen, GRAY, (x, line_top), (x, line_bottom), 1)
                        
                        for y in range(top, bottom + 1, BLOCK_SIZE):
                            if y % BLOCK_SIZE == 0 and y >= 40:
                                pygame.draw.line(screen, GRAY, (left, y), (right, y), 1)
                
                self.snake.draw()
                self.food.draw()
                
                if self.snake.score != self.prev_score or self.high_score != self.prev_high_score:
                    score_rect = pygame.Rect(0, 0, 200, 40)
                    high_score_rect = pygame.Rect(SCREEN_WIDTH - 200, 0, 200, 40)
                    
                    pygame.draw.rect(screen, GRAY, score_rect)
                    pygame.draw.rect(screen, GRAY, high_score_rect)
                    
                    self.draw_score()
                    
                    dirty_rects.append(score_rect)
                    dirty_rects.append(high_score_rect)
                    
                    self.prev_score = self.snake.score
                    self.prev_high_score = self.high_score
                
                for rect in all_dirty:
                    dirty_rects.append(rect.inflate(4, 4))
                
                if dirty_rects:
                    pygame.display.update(dirty_rects)
                else:
                    pygame.display.update()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            clock.tick(SPEED)

if __name__ == "__main__":
    game = Game()
    game.run()
