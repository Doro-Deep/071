import pygame
import sys

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
BROWN = (139, 69, 19)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
YELLOW = (255, 215, 0)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 100, 0)

PLAYER_COLOR = (30, 144, 255)
ENEMY_COLOR = (220, 20, 60)

RESOURCE_COLOR = (255, 215, 0)
NEST_PLAYER_COLOR = (30, 144, 255)
NEST_ENEMY_COLOR = (220, 20, 60)

UNIT_SPEED = 1.5
ATTACK_RANGE = 40
ATTACK_COOLDOWN = 60

ANT_COST = 20
BEE_COST = 40
LADYBUG_COST = 60

ANT_HEALTH = 50
BEE_HEALTH = 30
LADYBUG_HEALTH = 100

ANT_DAMAGE = 5
BEE_DAMAGE = 8
LADYBUG_DAMAGE = 12

ANT_SPEED = 2.0
BEE_SPEED = 3.5
LADYBUG_SPEED = 1.0

RESOURCE_MAX = 100
RESOURCE_REGEN_RATE = 0.5
INITIAL_RESOURCES = 100

NEST_HEALTH = 500
NEST_SIZE = 80

SPAWN_INTERVAL = 180

def get_chinese_font(size):
    font_names = [
        'microsoftyahei',
        'msyh',
        'simhei',
        'simsun',
        'pingfang',
        'stkaiti',
        'arialunicode',
    ]
    
    if sys.platform == 'win32':
        font_names = ['microsoftyahei', 'msyh', 'simhei', 'simsun'] + font_names
    
    for font_name in font_names:
        try:
            font = pygame.font.SysFont(font_name, size)
            test_surface = font.render('测试', True, BLACK)
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    
    try:
        default_font = pygame.font.Font(None, size)
        return default_font
    except:
        return pygame.font.SysFont(None, size)
