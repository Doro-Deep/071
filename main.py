import pygame
import config
from game import Game

def main():
    pygame.init()
    
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption('昆虫花园争夺战')
    
    icon = pygame.Surface((32, 32))
    icon.fill(config.GREEN)
    pygame.draw.circle(icon, config.YELLOW, (16, 16), 10)
    pygame.display.set_icon(icon)
    
    game = Game(screen)
    
    print('昆虫花园争夺战 - 游戏开始!')
    print('=' * 50)
    print('操作说明:')
    print('  - 点击底部按钮生成单位:')
    print('    * 蚂蚁: 低成本, 中等速度和生命值')
    print('    * 蜜蜂: 中等成本, 高速度, 低生命值')
    print('    * 瓢虫: 高成本, 低速度, 高生命值和攻击力')
    print('  - 占领花园中的资源点获取更多资源')
    print('  - 摧毁敌方巢穴即可获胜!')
    print('  - 保护好自己的巢穴!')
    print('=' * 50)
    
    game.run()
    
    pygame.quit()
    print('游戏结束!')

if __name__ == '__main__':
    main()
