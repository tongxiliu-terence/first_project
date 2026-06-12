import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 游戏常量
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
GRID_SIZE = 20
CELL_SIZE = WINDOW_WIDTH // GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
DARK_RED = (200, 0, 0)
BLUE = (0, 100, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)

# 方向常量
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class Snake:
    def __init__(self):
        # 初始蛇身：3节，位于屏幕中央
        center_x = GRID_SIZE // 2
        center_y = GRID_SIZE // 2
        self.body = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y)
        ]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grow_flag = False

    def change_direction(self, new_dir):
        # 防止蛇直接掉头
        if (new_dir[0] + self.direction[0] != 0 or
            new_dir[1] + self.direction[1] != 0):
            self.next_direction = new_dir

    def move(self):
        self.direction = self.next_direction
        head = self.body[0]
        new_head = (head[0] + self.direction[0],
                   head[1] + self.direction[1])

        # 将新头部插入
        self.body.insert(0, new_head)

        # 如果没吃到食物，移除尾部
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False

    def grow(self):
        self.grow_flag = True

    def check_collision(self):
        head = self.body[0]
        # 检查墙壁碰撞
        if (head[0] < 0 or head[0] >= GRID_SIZE or
            head[1] < 0 or head[1] >= GRID_SIZE):
            return True
        # 检查自身碰撞
        if head in self.body[1:]:
            return True
        return False

    def draw(self, screen):
        for i, segment in enumerate(self.body):
            x = segment[0] * CELL_SIZE
            y = segment[1] * CELL_SIZE
            rect = pygame.Rect(x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2)

            if i == 0:  # 蛇头
                pygame.draw.rect(screen, DARK_GREEN, rect)
                # 画眼睛
                eye_size = 4
                if self.direction == RIGHT:
                    eye1 = (x + CELL_SIZE - 8, y + 5)
                    eye2 = (x + CELL_SIZE - 8, y + CELL_SIZE - 9)
                elif self.direction == LEFT:
                    eye1 = (x + 8, y + 5)
                    eye2 = (x + 8, y + CELL_SIZE - 9)
                elif self.direction == UP:
                    eye1 = (x + 5, y + 8)
                    eye2 = (x + CELL_SIZE - 9, y + 8)
                else:  # DOWN
                    eye1 = (x + 5, y + CELL_SIZE - 8)
                    eye2 = (x + CELL_SIZE - 9, y + CELL_SIZE - 8)
                pygame.draw.circle(screen, WHITE, eye1, eye_size)
                pygame.draw.circle(screen, WHITE, eye2, eye_size)
                pygame.draw.circle(screen, BLACK, eye1, 2)
                pygame.draw.circle(screen, BLACK, eye2, 2)
            else:  # 蛇身
                pygame.draw.rect(screen, GREEN, rect)

class Food:
    def __init__(self, snake_body):
        self.position = self.random_position(snake_body)

    def random_position(self, snake_body):
        while True:
            pos = (random.randint(0, GRID_SIZE - 1),
                  random.randint(0, GRID_SIZE - 1))
            if pos not in snake_body:
                return pos

    def draw(self, screen):
        x = self.position[0] * CELL_SIZE
        y = self.position[1] * CELL_SIZE
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
        pygame.draw.circle(screen, RED, center, CELL_SIZE // 2 - 2)
        # 高光效果
        highlight = (x + CELL_SIZE // 3, y + CELL_SIZE // 3)
        pygame.draw.circle(screen, DARK_RED, highlight, 3)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🐍 贪吃蛇")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_small = pygame.font.Font(None, 36)
        self.reset_game()

    def reset_game(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.game_over = False
        self.paused = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        return False
                else:
                    if event.key == pygame.K_p:
                        self.paused = not self.paused
                    elif not self.paused:
                        if event.key in (pygame.K_UP, pygame.K_w):
                            self.snake.change_direction(UP)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self.snake.change_direction(DOWN)
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            self.snake.change_direction(LEFT)
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            self.snake.change_direction(RIGHT)
        return True

    def update(self):
        if self.game_over or self.paused:
            return

        self.snake.move()

        # 检查吃到食物
        if self.snake.body[0] == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food = Food(self.snake.body)

        # 检查碰撞
        if self.snake.check_collision():
            self.game_over = True

    def draw_grid(self):
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y), 1)

    def draw_score(self):
        score_text = self.font_small.render(f"得分: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

    def draw_game_over(self):
        # 半透明遮罩
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        # 游戏结束文字
        game_over_text = self.font_large.render("游戏结束", True, RED)
        text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 50))
        self.screen.blit(game_over_text, text_rect)

        # 得分
        score_text = self.font_small.render(f"最终得分: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 10))
        self.screen.blit(score_text, score_rect)

        # 提示
        hint_text = self.font_small.render("按 R 重新开始 | 按 Q 退出", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 60))
        self.screen.blit(hint_text, hint_rect)

    def draw_pause(self):
        pause_text = self.font_large.render("暂停", True, BLUE)
        text_rect = pause_text.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2))
        self.screen.blit(pause_text, text_rect)

    def draw(self):
        self.screen.fill(BLACK)
        self.draw_grid()
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        self.draw_score()

        if self.game_over:
            self.draw_game_over()
        elif self.paused:
            self.draw_pause()

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            # 控制游戏速度（随着得分增加而加快）
            speed = min(15 + self.score // 50, 30)
            self.clock.tick(speed)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    print("🐍 贪吃蛇小游戏")
    print("=" * 30)
    print("操作说明:")
    print("  ↑/W - 上移")
    print("  ↓/S - 下移")
    print("  ←/A - 左移")
    print("  →/D - 右移")
    print("  P   - 暂停/继续")
    print("=" * 30)

    game = Game()
    game.run()
