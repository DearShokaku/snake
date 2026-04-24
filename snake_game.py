# -*- coding: utf-8 -*-
import pygame
import random
import sys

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

font = pygame.font.SysFont('microsoftyahei', 35)
small_font = pygame.font.SysFont('microsoftyahei', 25)

class GameState:
    START = "start"
    PLAYING = "playing"
    GAME_OVER = "game_over"

class Snake:
    def __init__(self):
        self.body = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)]
        self.direction = (BLOCK_SIZE, 0)
        self.grow = False
        self.score = 0
        self.next_direction = None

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
        
        new_body = [new_head] + self.body
        
        if not self.grow:
            new_body.pop()
        else:
            self.grow = False
        
        self.body = new_body

    def change_direction(self, new_direction):
        self.next_direction = new_direction

    def grow_snake(self):
        self.grow = True
        self.score += 10

    def check_collision(self):
        head_x, head_y = self.body[0]
        
        if head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 40 or head_y >= SCREEN_HEIGHT:
            return True
        
        for segment in self.body[1:]:
            if segment == self.body[0]:
                return True
        
        return False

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
        self.generate()

    def generate(self):
        x = random.randrange(0, SCREEN_WIDTH - BLOCK_SIZE, BLOCK_SIZE)
        y = random.randrange(40, SCREEN_HEIGHT - BLOCK_SIZE, BLOCK_SIZE)
        self.position = (x, y)

    def check_position(self, snake_body):
        while self.position in snake_body:
            self.generate()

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
        if self.state == GameState.START:
            self.draw_start_screen()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over_screen()
        else:
            screen.fill(BLACK)
            
            pygame.draw.rect(screen, GRAY, [0, 0, SCREEN_WIDTH, 40])
            
            self.draw_grid()
            self.snake.draw()
            self.food.draw()
            self.draw_score()
        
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
