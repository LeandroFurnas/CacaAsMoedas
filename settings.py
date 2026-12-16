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
    enemy_speed = 3
    enemy_speed_increase = 0.5
    enemy_max_speed = 9
    enemy_direction_change = 12

    # False: o inimigo atravessa a muralha e ressalta nos limites do ecra.
    # True: o inimigo fica dentro da arena.
    enemy_inside_arena = False

    # Regras
    initial_lives = 3
    coins_per_level = 5
    coin_time_limit = 10.0  # Segundos para apanhar a proxima moeda
