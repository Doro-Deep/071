import pygame
import sys
import os

def test_font_render():
    print("=" * 60)
    print("Testing Chinese font rendering...")
    print("=" * 60)
    
    windir = os.environ.get('WINDIR', 'C:\\Windows')
    font_dir = os.path.join(windir, 'Fonts')
    
    font_candidates = [
        ('msyh.ttc', '微软雅黑'),
        ('msyhbd.ttc', '微软雅黑 Bold'),
        ('simhei.ttf', '黑体'),
        ('simsun.ttc', '宋体'),
        ('simkai.ttf', '楷体'),
    ]
    
    test_text = '蚂蚁蜜蜂瓢虫'
    
    for font_file, font_name in font_candidates:
        font_path = os.path.join(font_dir, font_file)
        if os.path.exists(font_path):
            try:
                font = pygame.font.Font(font_path, 32)
                text_surface = font.render(test_text, True, (255, 255, 255))
                width = text_surface.get_width()
                
                print(f"\n[Font Test] {font_name} ({font_file}):")
                print(f"  - File exists: Yes")
                print(f"  - Render width: {width} pixels")
                print(f"  - Expected minimum: ~{32 * 4} pixels (for 4 Chinese chars)")
                
                if width > 80:
                    print(f"  - Status: GOOD (Chinese rendering should work)")
                else:
                    print(f"  - Status: WARNING (width too small, may not render Chinese)")
                    
            except Exception as e:
                print(f"\n[Font Test] {font_name} ({font_file}):")
                print(f"  - File exists: Yes")
                print(f"  - Status: FAILED to load - {e}")
        else:
            print(f"\n[Font Test] {font_name} ({font_file}):")
            print(f"  - File exists: No")
    
    print("\n" + "=" * 60)

def main():
    print("Initializing Pygame...")
    pygame.init()
    
    print("Initializing Pygame Font module...")
    if not pygame.font.get_init():
        pygame.font.init()
        print("Font module initialized.")
    else:
        print("Font module already initialized.")
    
    test_font_render()
    
    import config
    from game import Game
    
    print("\nCreating game window...")
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption('昆虫花园争夺战')
    
    icon = pygame.Surface((32, 32))
    icon.fill(config.GREEN)
    pygame.draw.circle(icon, config.YELLOW, (16, 16), 10)
    pygame.display.set_icon(icon)
    
    print("Creating game instance...")
    game = Game(screen)
    
    print("\n" + "=" * 60)
    print('昆虫花园争夺战 - 游戏开始!')
    print('=' * 60)
    print('操作说明:')
    print('  - 点击底部按钮生成单位:')
    print('    * 蚂蚁: 低成本, 中等速度和生命值')
    print('    * 蜜蜂: 中等成本, 高速度, 低生命值')
    print('    * 瓢虫: 高成本, 低速度, 高生命值和攻击力')
    print('  - 占领花园中的资源点获取更多资源')
    print('  - 摧毁敌方巢穴即可获胜!')
    print('  - 保护好自己的巢穴!')
    print('=' * 60 + "\n")
    
    game.run()
    
    pygame.quit()
    print('游戏结束!')

if __name__ == '__main__':
    main()
