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

font = pygame.font.SysFont('arial', 35)
small_font = pygame.font.SysFont('arial', 25)

class GameState:
    START = "start"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"

class Snake:
    def __init__(self):
        self.body = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = (BLOCK_SIZE, 0)
        self.grow = False
        self.score = 0

    def move(self):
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
        dir_x, dir_y = self.direction
        new_dir_x, new_dir_y = new_direction
        
        if (dir_x + new_dir_x != 0) or (dir_y + new_dir_y != 0):
            self.direction = new_direction

    def grow_snake(self):
        self.grow = True
        self.score += 10

    def check_collision(self):
        head_x, head_y = self.body[0]
        
        if head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 0 or head_y >= SCREEN_HEIGHT:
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
        y = random.randrange(0, SCREEN_HEIGHT - BLOCK_SIZE, BLOCK_SIZE)
        self.position = (x, y)

    def check_position(self, snake_body):
        while self.position in snake_body:
            self.generate()

    def draw(self):
        x, y = self.position
        pygame.draw.rect(screen, RED, [x, y, BLOCK_SIZE, BLOCK_SIZE])
        pygame.draw.rect(screen, BLACK, [x, y, BLOCK_SIZE, BLOCK_SIZE], 1)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.state = GameState.START
        self.high_score = 0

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
                    elif event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset()
                    elif event.key == pygame.K_SPACE:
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
            pygame.draw.line(screen, GRAY, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, BLOCK_SIZE):
            pygame.draw.line(screen, GRAY, (0, y), (SCREEN_WIDTH, y), 1)

    def draw_score(self):
        score_text = font.render(f"得分: {self.snake.score}", True, WHITE)
        high_score_text = small_font.render(f"最高分: {self.high_score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        screen.blit(high_score_text, (10, 50))

    def draw_start_screen(self):
        screen.fill(BLACK)
        title_text = font.render("贪吃蛇游戏", True, GREEN)
        start_text = small_font.render("按 空格键 开始游戏", True, WHITE)
        instructions = small_font.render("方向键: 移动 | P: 暂停", True, WHITE)
        
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, SCREEN_HEIGHT // 2))
        screen.blit(instructions, (SCREEN_WIDTH // 2 - instructions.get_width() // 2, SCREEN_HEIGHT // 2 + 50))

    def draw_pause_screen(self):
        pause_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        pause_overlay.set_alpha(150)
        pause_overlay.fill(BLACK)
        screen.blit(pause_overlay, (0, 0))
        
        pause_text = font.render("游戏暂停", True, WHITE)
        resume_text = small_font.render("按 P 键继续游戏", True, WHITE)
        
        screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(resume_text, (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))

    def draw_game_over_screen(self):
        screen.fill(BLACK)
        game_over_text = font.render("游戏结束", True, RED)
        final_score = small_font.render(f"最终得分: {self.snake.score}", True, WHITE)
        high_score_text = small_font.render(f"最高分: {self.high_score}", True, WHITE)
        restart_text = small_font.render("按 空格键 或 R 重新开始", True, WHITE)
        
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(final_score, (SCREEN_WIDTH // 2 - final_score.get_width() // 2, SCREEN_HEIGHT // 2 - 30))
        screen.blit(high_score_text, (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

    def draw(self):
        if self.state == GameState.START:
            self.draw_start_screen()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over_screen()
        else:
            screen.fill(BLACK)
            self.draw_grid()
            self.snake.draw()
            self.food.draw()
            self.draw_score()
            
            if self.state == GameState.PAUSED:
                self.draw_pause_screen()
        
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
