"""종스크롤 슈팅 게임. 실행: python main.py"""
import sys
import random  # 회복 아이템 생성 확률 계산

import pygame

from settings import (
    WIDTH, HEIGHT, FPS, TITLE, HIGHSCORE_FILE, BEST_TIME_FILE,
    ENEMY_SPAWN_MS, START_LIVES, SCORE_PER_ENEMY,
    HEAL_DROP_CHANCE, MAX_LIVES,
    WHITE, YELLOW, RED, HUD_SHADE, GAME_OVER_SHADE,
)
from entities import Background, Player, Enemy, HealItem

SPAWN_ENEMY = pygame.USEREVENT + 1  # "적을 하나 만들 때가 됐다"는 타이머 이벤트


def load_high_score():
    """HIGHSCORE_FILE 에서 최고 점수를 읽어 돌려준다."""
    # TODO(F5): 파일에서 최고 점수를 읽어 int 로 반환할 것.
    #           파일이 없거나 내용이 숫자가 아니면 0 을 반환할 것.
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0


def save_high_score(score):
    """최고 점수를 HIGHSCORE_FILE 에 저장한다."""
    # TODO(F5): score 를 파일에 저장할 것. (다음 실행 때 load_high_score() 로 읽을 수 있게)
    with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
        f.write(str(score))

def load_best_time():
    try:
        with open(BEST_TIME_FILE, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return 0


def save_best_time(time_ms):
    try:
        with open(BEST_TIME_FILE, "w", encoding="utf-8") as f:
            f.write(str(time_ms))
    except OSError:
        pass

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        self.big_font = pygame.font.Font(None, 72)
        pygame.time.set_timer(SPAWN_ENEMY, ENEMY_SPAWN_MS)
        self.background = Background()
        # 밝은 배경 위에서도 글자가 보이도록 깔아 줄 반투명 어두운 막
        self.hud_shade = pygame.Surface((WIDTH, 44), pygame.SRCALPHA)
        self.hud_shade.fill(HUD_SHADE)
        self.dark_shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # 시작·게임 오버 화면용
        self.dark_shade.fill(GAME_OVER_SHADE)
        self.high_score = load_high_score()
        self.best_time_ms = load_best_time()
        self.running = True
        self.on_title = True  # True 면 시작 화면, SPACE 를 누르면 False 가 되며 게임 시작
        self.reset()

    def reset(self):
        """새 판을 시작한다. 스프라이트·점수·생명을 처음 상태로 되돌린다."""
        self.all_sprites = pygame.sprite.Group()  # 화면에 그릴 모든 스프라이트
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.heal_items = pygame.sprite.Group()  # 회복 아이템 관리 그룹
        self.player = Player()
        self.all_sprites.add(self.player)
        self.score = 0
        self.lives = START_LIVES
        self.game_over = False
        self.paused = False  # 게임 일시정지 상태 저장
        self.elapsed_ms = 0

    # ---------------- 입력 ----------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.on_title:
                self.handle_title_event(event)  # 시작 화면 입력은 여기서만 처리
            elif event.type == SPAWN_ENEMY and not self.game_over and not self.paused:
                enemy = Enemy()
                self.enemies.add(enemy)
                self.all_sprites.add(enemy)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                # TODO(F2): 스페이스 키를 누르면 self.player.shoot() 으로 총알을 만들어
                #           self.bullets 와 self.all_sprites 두 그룹에 넣을 것. (게임 오버 중에는 쏘지 않게)
                elif event.key == pygame.K_p and not self.game_over:
                    self.paused = not self.paused  # P 키를 누르면 일시정지 상태 전환

                     # 일시정지 중에는 적 생성 타이머를 멈추고, 재개하면 다시 시작
                    if self.paused:
                        pygame.time.set_timer(SPAWN_ENEMY, 0)
                    else:
                        pygame.time.set_timer(SPAWN_ENEMY, ENEMY_SPAWN_MS)
                elif event.key == pygame.K_SPACE and not self.game_over:
                    bullet = self.player.shoot()
                    self.bullets.add(bullet)
                    self.all_sprites.add(bullet)
                # TODO(F5): 게임 오버 상태에서 R 키를 누르면 self.reset() 으로 새 판을 시작할 것.
                elif event.key == pygame.K_r and self.game_over:
                    self.reset()

    def handle_title_event(self, event):
        """시작 화면의 입력: SPACE 면 새 판 시작, ESC 면 종료. (적 생성·발사 없음)"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.on_title = False
                self.reset()
            elif event.key == pygame.K_ESCAPE:
                self.running = False

    # ---------------- 갱신 ----------------
    def update(self):
        if self.game_over:
            return  # 게임 오버면 화면(배경 포함)을 멈춤.
        if self.paused:
            return  # 일시정지 중에는 모든 게임 요소 갱신 중단
        
        self.background.update()
        if self.on_title:
            return  # 시작 화면에서는 배경만 흐름.

        self.elapsed_ms += self.clock.get_time()
        self.player.update(pygame.key.get_pressed())
        self.bullets.update()
        self.enemies.update()
        self.heal_items.update()  # 회복 아이템 이동 및 화면 밖 제거

        # TODO(F3): 총알과 적이 부딪히면 둘 다 없애고, 맞힌 적 하나당 SCORE_PER_ENEMY 점을 더할 것.
        #           힌트: pygame.sprite.groupcollide
        
        hits = pygame.sprite.groupcollide(self.bullets, self.enemies, True, True)

        if hits:
            self.score += len(hits) * SCORE_PER_ENEMY

            # 처치한 적마다 20% 확률로 회복 아이템 생성
            for defeated_enemies in hits.values():
                for enemy in defeated_enemies:
                    if random.random() < HEAL_DROP_CHANCE:
                        heal_item = HealItem(
                            enemy.rect.centerx,
                            enemy.rect.centery
                        )

                        # 회복 아이템을 관리 그룹과 화면 출력 그룹에 추가
                        self.heal_items.add(heal_item)
                        self.all_sprites.add(heal_item)


        # TODO(F4): 적이 플레이어에 닿으면 그 적을 없애고 생명(self.lives)을 1 줄일 것.
        #           힌트: pygame.sprite.spritecollide
        player_hits = pygame.sprite.spritecollide(self.player, self.enemies, True)
        if player_hits:
            self.lives -= len(player_hits)
        # 플레이어가 회복 아이템을 획득했는지 확인
        collected_items = pygame.sprite.spritecollide(
            self.player, self.heal_items, True
        )

        if collected_items:
            # 회복 아이템 하나당 생명 1 증가, 최대 생명은 5개로 제한
            self.lives = min(self.lives + len(collected_items), MAX_LIVES)

        # 화면 아래로 지나간 적은 없앨 것.
        for enemy in list(self.enemies):
            if enemy.rect.top > HEIGHT:
                enemy.kill()
                # TODO(F4): 적이 아래로 지나갔으니 생명을 1 줄일 것.
                self.lives -= 1
                
        # TODO(F4): 생명이 0 이하가 되면 self.end_game() 을 실행할 것.
        if self.lives <= 0:
            self.end_game()

    def end_game(self):
        """게임 오버 처리."""
        self.game_over = True
        # TODO(F5): 이번 점수가 최고 점수보다 높으면 self.high_score 를 바꾸고 save_high_score() 로 저장할 것.
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)

        if self.elapsed_ms > self.best_time_ms:
            self.best_time_ms = self.elapsed_ms
            save_best_time(self.best_time_ms)

    # ---------------- 그리기 ----------------
    def draw_text(self, text, font, color, **position):
        """글자를 화면에 그린다. 예: self.draw_text("Hi", self.font, WHITE, center=(240, 320))"""
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(**position))
        
    def draw(self):
        self.background.draw(self.screen)
        if self.on_title:
            self.draw_title()
            pygame.display.flip()
            return
        self.all_sprites.draw(self.screen)
        if self.game_over:
            self.screen.blit(self.dark_shade, (0, 0))  # 게임 오버 글자가 잘 보이게
        self.screen.blit(self.hud_shade, (0, 0))  # 점수·생명 글자 뒤 어두운 띠
        self.draw_text(f"LIVES: {self.lives}", self.font, WHITE, topright=(WIDTH - 10, 10))
        # TODO(F3): 화면 왼쪽 위에 현재 점수를 "SCORE: 120" 형태로 표시할 것.
        score_text = self.font.render(f"SCORE: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))
        self.draw_text(f"TIME: {self.elapsed_ms // 1000}s",
               self.font, WHITE, midtop=(WIDTH // 2, 10))
        # 일시정지 상태일 때 화면을 어둡게 하고 안내 문구 표시
        if self.paused:
            self.screen.blit(self.dark_shade, (0, 0))
            self.draw_text("PAUSED", self.big_font, YELLOW, center=(WIDTH // 2, HEIGHT // 2 - 30))
            self.draw_text("Press P to resume", self.font, WHITE, center=(WIDTH // 2, HEIGHT // 2 + 35))
        if self.game_over:
            self.draw_game_over()
        pygame.display.flip()

    def draw_title(self):
        """시작 화면: 게임 이름, 플레이어 그림, 조작 안내, 깜빡이는 시작 안내."""
        cx = WIDTH // 2
        self.screen.blit(self.dark_shade, (0, 0))
        self.draw_text(TITLE, self.big_font, YELLOW, center=(cx, 150))
        self.screen.blit(self.player.image, self.player.image.get_rect(center=(cx, 270)))
        # 시작 화면 조작 안내에 일시정지 키 추가
        controls = ("ARROWS : Move", "SPACE : Shoot", "P : Pause (In-Game)", "R : Restart", "ESC : Quit")
        for i, line in enumerate(controls):
            self.draw_text(line, self.font, WHITE, center=(cx, 370 + i * 34))
        if pygame.time.get_ticks() // 500 % 2 == 0:  # 0.5초마다 깜빡임
            self.draw_text("Press SPACE to start", self.font, YELLOW, center=(cx, 540))

    def draw_game_over(self):
        cx = WIDTH // 2
        cy = HEIGHT // 2

        self.draw_text("GAME OVER", self.font, WHITE,
                    center=(cx, cy - 30))
        self.draw_text(f"SCORE: {self.score}", self.font, WHITE,
                    center=(cx, cy + 20))
        self.draw_text(f"HIGH SCORE: {self.high_score}", self.font, WHITE,
                    center=(cx, cy + 50))
        self.draw_text(f"BEST TIME: {self.best_time_ms // 1000}s",
                    self.font, WHITE, center=(cx, cy + 80))
        self.draw_text("Press R to restart", self.font, WHITE,
                    center=(cx, cy + 130))

    # ---------------- 게임 루프 ----------------
    def step(self):
        """한 프레임: 입력 → 갱신 → 그리기."""
        self.handle_events()
        self.update()
        self.draw()

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.step()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
    sys.exit()
