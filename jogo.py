# Caca as Moedas
# Nome: Leandro Peixoto
# Numero: preencher
# Data: 16/12/2026

import math
import random
import sys
import pygame
from settings import Settings


class CacaAsMoedas:
    def __init__(self):
        pygame.init()
        self.settings = Settings()
        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height)
        )
        pygame.display.set_caption(self.settings.screen_caption)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 68)
        self.button_font = pygame.font.Font(None, 34)
        self.running = True
        self.state = "menu"
        self.best_score = 0

        # Retangulos da arena e dos objetos
        self.arena = pygame.Rect(
            self.settings.wall_margin,
            self.settings.wall_margin,
            self.settings.screen_width - 2 * self.settings.wall_margin,
            self.settings.screen_height - 2 * self.settings.wall_margin,
        )
        self.play_area = self.arena.inflate(
            -2 * self.settings.wall_thickness,
            -2 * self.settings.wall_thickness,
        )
        self.screen_bounds = self.screen.get_rect()
        self.player = pygame.Rect(0, 0, self.settings.player_size,
                                  self.settings.player_size)
        self.coin = pygame.Rect(0, 0, self.settings.coin_size,
                                self.settings.coin_size)
        self.enemy = pygame.Rect(0, 0, self.settings.enemy_size,
                                 self.settings.enemy_size)

        # Botoes dos menus
        cx = self.settings.screen_width // 2
        cy = self.settings.screen_height // 2
        self.start_button = pygame.Rect(cx - 120, cy + 70, 240, 55)
        self.exit_button = pygame.Rect(cx - 120, cy + 140, 240, 55)
        self.resume_button = pygame.Rect(cx - 120, cy - 25, 240, 55)
        self.pause_exit_button = pygame.Rect(cx - 120, cy + 45, 240, 55)
        self.restart_button = pygame.Rect(cx - 120, cy + 85, 240, 55)
        self.game_exit_button = pygame.Rect(cx - 120, cy + 155, 240, 55)

        self.reset_round()

    def reset_round(self):
        """Repor pontos, vidas e posicoes para uma nova partida."""
        self.score = 0
        self.lives = self.settings.initial_lives
        self.enemy_speed = self.settings.enemy_speed
        self.coin_timer = self.settings.coin_time_limit
        self.player.center = self.play_area.center

        bounds = self.get_enemy_bounds()
        self.enemy.center = (bounds.centerx + 100, bounds.centery - 100)
        self.enemy.clamp_ip(bounds)

        self.enemy_velocity = pygame.Vector2(1, 0.7)
        self.enemy_velocity.scale_to_length(self.enemy_speed)
        self.enemy_collision_ready = True
        self.place_coin()

    def get_enemy_bounds(self):
        if self.settings.enemy_inside_arena:
            return self.play_area
        return self.screen_bounds

    def place_coin(self):
        """Colocar a moeda dentro da arena, longe dos outros objetos."""
        for _ in range(100):
            self.coin.x = random.randint(
                self.play_area.left,
                self.play_area.right - self.coin.width,
            )
            self.coin.y = random.randint(
                self.play_area.top,
                self.play_area.bottom - self.coin.height,
            )
            if (not self.coin.colliderect(self.player)
                    and not self.coin.colliderect(self.enemy)):
                return

    def start_game(self):
        self.reset_round()
        self.state = "playing"

    def run_game(self):
        while self.running:
            delta_time = self.clock.tick(self.settings.fps) / 1000
            self.check_events()

            if self.state == "playing":
                self.update_player()
                self.update_enemy()
                coin_collected, life_lost = self.check_collisions()

                # O contador so avanca enquanto o jogo esta a decorrer.
                if (self.state == "playing" and not coin_collected
                        and not life_lost):
                    self.update_coin_timer(delta_time)

            self.draw_screen()

        pygame.quit()
        sys.exit()

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == "playing":
                        self.state = "paused"
                    elif self.state in ("menu", "game_over"):
                        self.running = False
                elif self.state == "menu" and event.key in (
                    pygame.K_RETURN, pygame.K_SPACE
                ):
                    self.start_game()
                elif self.state == "game_over" and event.key == pygame.K_r:
                    self.start_game()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.check_button_click(event.pos)

    def check_button_click(self, position):
        if self.state == "menu":
            if self.start_button.collidepoint(position):
                self.start_game()
            elif self.exit_button.collidepoint(position):
                self.running = False

        elif self.state == "paused":
            if self.resume_button.collidepoint(position):
                self.state = "playing"
            elif self.pause_exit_button.collidepoint(position):
                self.running = False

        elif self.state == "game_over":
            if self.restart_button.collidepoint(position):
                self.start_game()
            elif self.game_exit_button.collidepoint(position):
                self.running = False

    def update_player(self):
        keys = pygame.key.get_pressed()
        move = pygame.Vector2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move.x += 1

        if move.length_squared() > 0:
            move = move.normalize() * self.settings.player_speed
            self.player.x += round(move.x)
            self.player.y += round(move.y)
        self.player.clamp_ip(self.play_area)

    def update_enemy(self):
        self.enemy.x += round(self.enemy_velocity.x)
        self.enemy.y += round(self.enemy_velocity.y)
        bounds = self.get_enemy_bounds()

        hit_x = False
        hit_y = False
        if self.enemy.left < bounds.left:
            self.enemy.left = bounds.left
            self.enemy_velocity.x = abs(self.enemy_velocity.x)
            hit_x = True
        elif self.enemy.right > bounds.right:
            self.enemy.right = bounds.right
            self.enemy_velocity.x = -abs(self.enemy_velocity.x)
            hit_x = True

        if self.enemy.top < bounds.top:
            self.enemy.top = bounds.top
            self.enemy_velocity.y = abs(self.enemy_velocity.y)
            hit_y = True
        elif self.enemy.bottom > bounds.bottom:
            self.enemy.bottom = bounds.bottom
            self.enemy_velocity.y = -abs(self.enemy_velocity.y)
            hit_y = True

        if hit_x or hit_y:
            # Pequena mudanca aleatoria de direcao, mantendo a velocidade.
            self.enemy_velocity.rotate_ip(random.uniform(
                -self.settings.enemy_direction_change,
                self.settings.enemy_direction_change,
            ))
            if hit_x:
                if self.enemy.left == bounds.left:
                    self.enemy_velocity.x = abs(self.enemy_velocity.x)
                else:
                    self.enemy_velocity.x = -abs(self.enemy_velocity.x)
            if hit_y:
                if self.enemy.top == bounds.top:
                    self.enemy_velocity.y = abs(self.enemy_velocity.y)
                else:
                    self.enemy_velocity.y = -abs(self.enemy_velocity.y)
            self.enemy_velocity.scale_to_length(self.enemy_speed)

    def check_collisions(self):
        coin_collected = False
        life_lost = False

        if self.player.colliderect(self.coin):
            self.score += 1
            self.best_score = max(self.best_score, self.score)
            self.coin_timer = self.settings.coin_time_limit
            self.place_coin()
            coin_collected = True

            # A velocidade aumenta a cada cinco moedas.
            if self.score % self.settings.coins_per_level == 0:
                self.enemy_speed = min(
                    self.enemy_speed + self.settings.enemy_speed_increase,
                    self.settings.enemy_max_speed,
                )
                self.enemy_velocity.scale_to_length(self.enemy_speed)

        if self.player.colliderect(self.enemy):
            if self.enemy_collision_ready:
                self.lives -= 1
                self.enemy_collision_ready = False
                self.player.center = self.play_area.center
                self.coin_timer = self.settings.coin_time_limit
                life_lost = True
        else:
            self.enemy_collision_ready = True

        if self.lives <= 0:
            self.lives = 0
            self.state = "game_over"

        return coin_collected, life_lost

    def update_coin_timer(self, delta_time):
        """Retirar uma vida se nenhuma moeda for apanhada a tempo."""
        self.coin_timer -= delta_time

        if self.coin_timer <= 0:
            self.lives -= 1
            self.player.center = self.play_area.center
            self.enemy_collision_ready = False
            self.coin_timer = self.settings.coin_time_limit

            if self.lives <= 0:
                self.lives = 0
                self.state = "game_over"

    def draw_text(self, text, y, font=None):
        if font is None:
            font = self.font
        image = font.render(text, True, (255, 255, 255))
        rect = image.get_rect(center=(self.settings.screen_width // 2, y))
        self.screen.blit(image, rect)

    def draw_button(self, rect, text):
        pygame.draw.rect(self.screen, (45, 85, 125), rect)
        pygame.draw.rect(self.screen, (220, 230, 245), rect, 2)
        image = self.button_font.render(text, True, (255, 255, 255))
        self.screen.blit(image, image.get_rect(center=rect.center))

    def draw_game(self):
        pygame.draw.rect(self.screen, (150, 150, 150), self.arena,
                         self.settings.wall_thickness)
        pygame.draw.rect(self.screen, (0, 200, 255), self.player)
        pygame.draw.rect(self.screen, (255, 215, 0), self.coin)
        pygame.draw.rect(self.screen, (255, 50, 50), self.enemy)

        self.screen.blit(self.font.render(
            f"Pontuacao: {self.score}", True, (255, 255, 255)), (20, 20))
        self.screen.blit(self.font.render(
            f"Vidas: {self.lives}", True, (255, 255, 255)), (20, 58))
        self.screen.blit(self.font.render(
            f"Recorde: {self.best_score}", True, (255, 255, 255)), (20, 96))
        self.screen.blit(self.font.render(
            f"Tempo: {math.ceil(self.coin_timer)}s",
            True, (255, 255, 255)), (20, 134))

    def draw_screen(self):
        self.screen.fill(self.settings.bg_color)

        if self.state == "playing":
            self.draw_game()

        elif self.state == "menu":
            self.draw_text("CAÇA ÀS MOEDAS", 260, self.title_font)
            self.draw_text("Apanha moedas antes de o tempo acabar.", 330)
            self.draw_text("Controlos: WASD ou setas", 370)
            self.draw_text(f"Recorde da sessao: {self.best_score}", 410)
            self.draw_button(self.start_button, "Comecar")
            self.draw_button(self.exit_button, "Sair")

        elif self.state == "paused":
            self.draw_game()
            shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 180))
            self.screen.blit(shade, (0, 0))
            self.draw_text("PAUSA", 320, self.title_font)
            self.draw_button(self.resume_button, "Retomar")
            self.draw_button(self.pause_exit_button, "Sair do jogo")

        elif self.state == "game_over":
            self.draw_game()
            shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 190))
            self.screen.blit(shade, (0, 0))
            self.draw_text("FIM DE JOGO", 270, self.title_font)
            self.draw_text(f"Pontuacao final: {self.score}", 340)
            self.draw_text(f"Recorde da sessao: {self.best_score}", 380)
            self.draw_text("Tambem podes carregar em R.", 420)
            self.draw_button(self.restart_button, "Jogar novamente")
            self.draw_button(self.game_exit_button, "Sair")

        pygame.display.flip()


if __name__ == "__main__":
    CacaAsMoedas().run_game()
