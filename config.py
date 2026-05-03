import pygame
import sys
import os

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

SPAWN_INTERVAL = 60

_font_cache = {}

def get_windows_font_paths():
    font_paths = []
    
    try:
        windir = os.environ.get('WINDIR', 'C:\\Windows')
        font_dir = os.path.join(windir, 'Fonts')
        
        font_candidates = [
            'msyh.ttc',
            'msyhbd.ttc',
            'simhei.ttf',
            'simsun.ttc',
            'simkai.ttf',
            'STKAITI.TTF',
            'SIMLI.TTF',
            'SIMYOU.TTF',
        ]
        
        for font_name in font_candidates:
            font_path = os.path.join(font_dir, font_name)
            if os.path.exists(font_path):
                font_paths.append(font_path)
    except Exception as e:
        print(f"[Font Error] Error checking Windows fonts: {e}")
    
    return font_paths

def get_chinese_font(size):
    global _font_cache
    
    cache_key = size
    if cache_key in _font_cache:
        return _font_cache[cache_key]
    
    print(f"[Font Debug] Trying to get Chinese font for size {size}")
    
    font = None
    
    if sys.platform == 'win32':
        print("[Font Debug] Windows platform detected")
        
        font_paths = get_windows_font_paths()
        print(f"[Font Debug] Found font paths: {font_paths}")
        
        for font_path in font_paths:
            try:
                print(f"[Font Debug] Trying font path: {font_path}")
                font = pygame.font.Font(font_path, size)
                
                test_surface = font.render('蚂蚁蜜蜂瓢虫测试', True, BLACK)
                width = test_surface.get_width()
                
                print(f"[Font Debug] Font render test: width={width}")
                
                if width > size * 2:
                    print(f"[Font Debug] Successfully loaded font: {font_path}")
                    _font_cache[cache_key] = font
                    return font
                else:
                    print(f"[Font Debug] Font rendered width too small, skipping: {width}")
            except Exception as e:
                print(f"[Font Debug] Failed to load font {font_path}: {e}")
                continue
        
        font_names = [
            'microsoftyahei',
            'msyh',
            'simhei',
            'simsun',
            'stkaiti',
        ]
        
        for font_name in font_names:
            try:
                print(f"[Font Debug] Trying SysFont: {font_name}")
                font = pygame.font.SysFont(font_name, size)
                
                test_surface = font.render('蚂蚁蜜蜂瓢虫测试', True, BLACK)
                width = test_surface.get_width()
                
                print(f"[Font Debug] SysFont render test: width={width}")
                
                if width > size * 2:
                    print(f"[Font Debug] Successfully loaded SysFont: {font_name}")
                    _font_cache[cache_key] = font
                    return font
            except Exception as e:
                print(f"[Font Debug] Failed to load SysFont {font_name}: {e}")
                continue
    
    if sys.platform == 'darwin':
        font_names = [
            'pingfang',
            'stkaiti',
            'apple symbols',
        ]
        for font_name in font_names:
            try:
                font = pygame.font.SysFont(font_name, size)
                test_surface = font.render('测试', True, BLACK)
                if test_surface.get_width() > 0:
                    _font_cache[cache_key] = font
                    return font
            except:
                continue
    
    try:
        font_paths = pygame.font.get_fonts()
        print(f"[Font Debug] Available fonts: {font_paths[:10] if font_paths else 'None'}")
        
        for font_name in font_paths[:20] if font_paths else []:
            try:
                if 'chinese' in font_name.lower() or 'cjk' in font_name.lower() or 'asian' in font_name.lower():
                    font = pygame.font.SysFont(font_name, size)
                    test_surface = font.render('测试', True, BLACK)
                    if test_surface.get_width() > 0:
                        _font_cache[cache_key] = font
                        return font
            except:
                continue
    except Exception as e:
        print(f"[Font Error] Error getting font list: {e}")
    
    print("[Font Debug] All Chinese font attempts failed, using default font")
    
    try:
        default_font = pygame.font.Font(None, size)
        _font_cache[cache_key] = default_font
        return default_font
    except:
        try:
            default_font = pygame.font.SysFont(None, size)
            _font_cache[cache_key] = default_font
            return default_font
        except:
            return None
