class Settings:
    """Definicoes principais do jogo."""

    # Janela
    screen_width = 1200
    screen_height = 800
    screen_caption = "Caca as Moedas"
    fps = 60
    bg_color = (25, 25, 40)

    # Arena e jogador
    wall_margin = 100
    wall_thickness = 15
    player_size = 30
    player_speed = 5

    # Moeda
    coin_size = 20

    # Inimigo
    enemy_size = 35
    enemy_speed = 6
    enemy_speed_increase = 1.7
    enemy_max_speed = 35
    # False: o inimigo pode atravessar a muralha, mas fica no ecra.
    # True: o inimigo fica limitado ao interior da arena.
    enemy_inside_arena = True

    # Regras
    initial_lives = 3
    coins_per_level = 3
    coin_time_limit = 10.0  # Segundos para apanhar a proxima moeda
