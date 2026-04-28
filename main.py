#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞机大战游戏主入口
技术栈：Python3 + Pygame
功能：完整的飞机大战游戏，包含玩家控制、敌机生成、碰撞检测、道具系统等
"""

import pygame
import sys
import random
import os

# 尝试导入游戏模块
try:
    from config import *
    from player import Player
    from enemy import Enemy
    from bullet import Bullet
    from powerup import PowerUp
    from explosion import Explosion
    from collision import CollisionManager
    from audio import AudioManager
    from boss import Boss, BulletBoss
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保所有必要的游戏模块文件存在")
    sys.exit(1)


class Game:
    """游戏主类，负责游戏的整体控制和管理"""

    def __init__(self):
        """初始化游戏"""
        # 初始化Pygame
        pygame.init()
        
        # 设置窗口标题
        pygame.display.set_caption("飞机大战")
        
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        
        # 创建时钟对象，控制游戏帧率
        self.clock = pygame.time.Clock()
        
        # 初始化游戏状态
        self.game_state = GAME_STATE_MENU  # 游戏状态：菜单/游戏中/暂停/游戏结束
        self.score = 0  # 得分
        self.level = 1  # 等级
        self.high_score = self._load_high_score()  # 最高分
        
        # 初始化游戏对象组
        self._init_game_objects()
        
        # 初始化音频管理器
        try:
            self.audio_manager = AudioManager()
        except Exception as e:
            print(f"音频管理器初始化失败: {e}")
            self.audio_manager = None
        
        # 初始化碰撞管理器
        self.collision_manager = CollisionManager()
        
        # 游戏时间控制
        self.start_time = 0
        self.elapsed_time = 0
        
        # 敌机生成计时器
        self.enemy_spawn_timer = 0
        
        # 道具生成计时器
        self.powerup_spawn_timer = 0
        
        # 玩家无敌状态
        self.player_invincible = False
        self.invincible_timer = 0
        
        # 玩家子弹威力
        self.player_bullet_power = 1
        
        # Boss相关变量
        self.enemies_killed = 0  # 已击杀敌机数量（用于触发Boss）
        self.boss_level = 1  # 当前Boss等级
        self.boss = None  # 当前Boss对象
        self.boss_active = False  # Boss是否处于活动状态
        self.boss_appeared = False  # 当前阶段是否已出现过Boss

    def _init_game_objects(self):
        """初始化游戏对象组"""
        # 玩家飞机
        self.player = None
        
        # 游戏对象组
        self.player_bullets = pygame.sprite.Group()  # 玩家子弹
        self.enemy_bullets = pygame.sprite.Group()  # 敌机子弹
        self.boss_bullets = pygame.sprite.Group()  # Boss子弹
        self.enemies = pygame.sprite.Group()  # 敌机
        self.powerups = pygame.sprite.Group()  # 道具
        self.explosions = pygame.sprite.Group()  # 爆炸特效
        
        # Boss相关重置
        self.boss = None
        self.boss_active = False

    def _load_high_score(self):
        """加载最高分"""
        try:
            if os.path.exists(HIGH_SCORE_FILE):
                with open(HIGH_SCORE_FILE, 'r') as f:
                    return int(f.read())
        except Exception as e:
            print(f"加载最高分失败: {e}")
        return 0

    def _save_high_score(self):
        """保存最高分"""
        try:
            with open(HIGH_SCORE_FILE, 'w') as f:
                f.write(str(self.high_score))
        except Exception as e:
            print(f"保存最高分失败: {e}")

    def _get_chinese_font(self, font_size):
        """
        获取支持中文的字体
        参数:
            font_size: 字体大小
        返回:
            pygame.font.Font对象
        """
        # 尝试的中文字体列表（按优先级排序）
        chinese_fonts = [
            "simhei",        # 黑体
            "msyh",           # 微软雅黑
            "simsun",         # 宋体
            "simkai",         # 楷体
            "fangsong",       # 仿宋
            "microsoftyahei", # 微软雅黑（全称）
            "notosanscjksc",  # Noto Sans CJK SC
        ]
        
        # 尝试每个中文字体
        for font_name in chinese_fonts:
            try:
                font = pygame.font.SysFont(font_name, font_size)
                # 测试是否能渲染中文
                test_surface = font.render("测试", True, WHITE)
                return font
            except:
                continue
        
        # 如果所有中文字体都失败，尝试使用默认字体
        try:
            font = pygame.font.SysFont(None, font_size)
            return font
        except:
            # 最后尝试创建一个基本字体
            return pygame.font.Font(None, font_size)

    def _draw_text(self, text, font_size, color, x, y, center=False):
        """
        在屏幕上绘制文本
        参数:
            text: 要显示的文本
            font_size: 字体大小
            color: 字体颜色
            x, y: 文本位置
            center: 是否居中显示
        """
        # 获取支持中文的字体
        font = self._get_chinese_font(font_size)
        
        # 渲染文本（启用抗锯齿）
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
            self.screen.blit(text_surface, text_rect)
        else:
            self.screen.blit(text_surface, (x, y))

    def _create_player(self):
        """创建玩家飞机"""
        self.player = Player()
        # 设置玩家飞机初始位置在屏幕底部中央
        self.player.rect.centerx = SCREEN_WIDTH // 2
        self.player.rect.bottom = SCREEN_HEIGHT - 50

    def _spawn_enemy(self):
        """生成敌机"""
        # 根据游戏等级调整敌机速度和生成频率
        base_speed = 1 + (self.level - 1) * 0.5
        # 随机选择敌机类型
        enemy_type = random.choice(ENEMY_TYPES)
        
        # 创建敌机
        enemy = Enemy(enemy_type, base_speed)
        # 随机设置敌机初始X位置
        enemy.rect.x = random.randint(0, SCREEN_WIDTH - enemy.rect.width)
        # 设置敌机初始Y位置在屏幕上方
        enemy.rect.y = -enemy.rect.height
        
        # 添加到敌机组
        self.enemies.add(enemy)

    def _spawn_powerup(self):
        """生成道具"""
        # 随机选择道具类型
        powerup_type = random.choice(POWERUP_TYPES)
        
        # 创建道具
        powerup = PowerUp(powerup_type)
        # 随机设置道具初始X位置
        powerup.rect.x = random.randint(0, SCREEN_WIDTH - powerup.rect.width)
        # 设置道具初始Y位置在屏幕上方
        powerup.rect.y = -powerup.rect.height
        
        # 添加到道具组
        self.powerups.add(powerup)

    def _spawn_boss(self):
        """生成Boss"""
        # 创建Boss
        self.boss = Boss(level=self.boss_level)
        
        # 设置Boss活动状态
        self.boss_active = True
        self.boss_appeared = True
        
        # 清空当前敌机（Boss出现时，普通敌机暂停生成）
        # 但不清除已经在屏幕上的敌机
        
        print(f"Boss出现！等级: {self.boss_level}")

    def _boss_shoot(self):
        """Boss射击"""
        if not self.boss or not self.boss_active:
            return
        
        # 检查Boss是否可以射击
        if self.boss.can_shoot():
            # Boss射击，获取子弹列表
            bullets = self.boss.shoot()
            
            # 添加到Boss子弹组
            for bullet in bullets:
                self.boss_bullets.add(bullet)

    def _check_boss_spawn(self):
        """检查是否应该生成Boss"""
        # 如果Boss已经活动，不生成
        if self.boss_active:
            return
        
        # 如果当前阶段已出现过Boss，不生成（等待击杀计数重置）
        if self.boss_appeared:
            return
        
        # 检查是否已击杀足够数量的敌机
        if self.enemies_killed >= ENEMIES_TO_KILL_FOR_BOSS:
            # 生成Boss
            self._spawn_boss()
            
            # 重置击杀计数（但Boss等级不重置，消灭完Boss后才重置）
            self.enemies_killed = 0

    def _handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            # 处理退出事件
            if event.type == pygame.QUIT:
                self._quit_game()
            
            # 处理键盘事件
            elif event.type == pygame.KEYDOWN:
                # ESC键退出游戏
                if event.key == pygame.K_ESCAPE:
                    self._quit_game()
                
                # P键暂停/继续游戏
                elif event.key == pygame.K_p:
                    if self.game_state == GAME_STATE_PLAYING:
                        self.game_state = GAME_STATE_PAUSED
                    elif self.game_state == GAME_STATE_PAUSED:
                        self.game_state = GAME_STATE_PLAYING
                
                # 空格键在菜单或游戏结束时重新开始游戏
                elif event.key == pygame.K_SPACE:
                    if self.game_state in [GAME_STATE_MENU, GAME_STATE_GAME_OVER]:
                        self._restart_game()
            
            # 处理鼠标点击事件（发射子弹）
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_state == GAME_STATE_PLAYING and self.player:
                    self._player_shoot()
            
            # 处理菜单或游戏结束时的点击事件
            elif event.type == pygame.MOUSEBUTTONUP:
                if self.game_state in [GAME_STATE_MENU, GAME_STATE_GAME_OVER]:
                    self._restart_game()

    def _player_shoot(self):
        """玩家发射子弹"""
        if self.player:
            # 根据子弹威力创建子弹
            if self.player_bullet_power == 1:
                # 单发子弹
                bullet = Bullet(self.player.rect.centerx, self.player.rect.top, BULLET_TYPE_PLAYER)
                self.player_bullets.add(bullet)
            elif self.player_bullet_power == 2:
                # 双发子弹
                bullet1 = Bullet(self.player.rect.centerx - 15, self.player.rect.top, BULLET_TYPE_PLAYER)
                bullet2 = Bullet(self.player.rect.centerx + 15, self.player.rect.top, BULLET_TYPE_PLAYER)
                self.player_bullets.add(bullet1, bullet2)
            elif self.player_bullet_power >= 3:
                # 三发子弹（散射）
                bullet1 = Bullet(self.player.rect.centerx - 20, self.player.rect.top, BULLET_TYPE_PLAYER)
                bullet2 = Bullet(self.player.rect.centerx, self.player.rect.top, BULLET_TYPE_PLAYER)
                bullet3 = Bullet(self.player.rect.centerx + 20, self.player.rect.top, BULLET_TYPE_PLAYER)
                self.player_bullets.add(bullet1, bullet2, bullet3)
            
            # 播放射击音效
            if self.audio_manager:
                self.audio_manager.play_shoot()

    def _enemy_shoot(self):
        """敌机发射子弹"""
        # 根据游戏等级增加射击概率
        # 等级越高，射击概率越大
        level_multiplier = 1 + (self.level - 1) * 0.3  # 每级增加30%的射击概率
        
        for enemy in self.enemies:
            # 敌机随机发射子弹 - 根据等级和敌机类型调整概率
            # 同时考虑敌机自身的射击概率和等级加成
            base_probability = getattr(enemy, 'shoot_probability', ENEMY_SHOOT_PROBABILITY)
            adjusted_probability = base_probability * level_multiplier
            
            # 限制最大射击概率，避免过于频繁
            max_probability = 0.05  # 最大5%的概率每帧射击
            final_probability = min(adjusted_probability, max_probability)
            
            if random.random() < final_probability:
                bullet = Bullet(enemy.rect.centerx, enemy.rect.bottom, BULLET_TYPE_ENEMY)
                self.enemy_bullets.add(bullet)

    def _update_game(self):
        """更新游戏状态"""
        if self.game_state != GAME_STATE_PLAYING:
            return
        
        # 更新玩家
        if self.player:
            self.player.update()
        
        # 更新玩家子弹
        self.player_bullets.update()
        
        # 更新敌机（只有当Boss不活动时才更新普通敌机的生成）
        if not self.boss_active:
            self.enemies.update()
        else:
            # Boss活动时，普通敌机继续移动但不生成新的
            self.enemies.update()
        
        # 更新Boss
        if self.boss and self.boss_active:
            self.boss.update()
        
        # 更新敌机子弹
        self.enemy_bullets.update()
        
        # 更新Boss子弹
        self.boss_bullets.update()
        
        # 更新道具
        self.powerups.update()
        
        # 更新爆炸特效
        self.explosions.update()
        
        # 敌机发射子弹（只有当Boss不活动时）
        if not self.boss_active:
            self._enemy_shoot()
        
        # Boss射击
        self._boss_shoot()
        
        # 生成敌机（只有当Boss不活动时）
        if not self.boss_active:
            self._generate_enemies()
        
        # 生成道具
        self._generate_powerups()
        
        # 检查是否应该生成Boss
        self._check_boss_spawn()
        
        # 碰撞检测
        self._check_collisions()
        
        # 更新游戏等级
        self._update_level()
        
        # 处理无敌状态
        self._handle_invincible()

    def _generate_enemies(self):
        """生成敌机"""
        # 根据游戏等级调整生成频率
        spawn_interval = max(ENEMY_SPAWN_INTERVAL - (self.level - 1) * 50, 500)
        
        self.enemy_spawn_timer += self.clock.get_time()
        if self.enemy_spawn_timer >= spawn_interval:
            self._spawn_enemy()
            self.enemy_spawn_timer = 0

    def _generate_powerups(self):
        """生成道具"""
        self.powerup_spawn_timer += self.clock.get_time()
        if self.powerup_spawn_timer >= POWERUP_SPAWN_INTERVAL:
            self._spawn_powerup()
            self.powerup_spawn_timer = 0

    def _check_collisions(self):
        """检测所有碰撞"""
        if not self.player:
            return
        
        # 玩家子弹击中敌机
        for bullet in self.player_bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, self.enemies, False)
            for enemy in hit_enemies:
                # 敌机受到伤害
                enemy.health -= self.player_bullet_power
                bullet.kill()
                
                # 播放击中音效
                if self.audio_manager:
                    self.audio_manager.play_hit()
                
                # 检查敌机是否被摧毁
                if enemy.health <= 0:
                    # 创建爆炸特效
                    explosion = Explosion(enemy.rect.centerx, enemy.rect.centery)
                    self.explosions.add(explosion)
                    
                    # 增加得分
                    self.score += enemy.points
                    
                    # 增加击杀计数（用于触发Boss）
                    if not self.boss_active:
                        self.enemies_killed += 1
                    
                    # 播放爆炸音效
                    if self.audio_manager:
                        self.audio_manager.play_explosion()
                    
                    # 移除敌机
                    enemy.kill()
        
        # 玩家子弹击中Boss
        if self.boss and self.boss_active:
            for bullet in self.player_bullets:
                # 检测子弹是否击中Boss
                if pygame.sprite.collide_rect(bullet, self.boss):
                    # Boss受到伤害
                    boss_defeated = self.boss.take_damage(self.player_bullet_power)
                    bullet.kill()
                    
                    # 播放击中音效
                    if self.audio_manager:
                        self.audio_manager.play_hit()
                    
                    # 检查Boss是否被击败
                    if boss_defeated:
                        # 创建大爆炸特效
                        explosion = Explosion(self.boss.rect.centerx, self.boss.rect.centery, size="large")
                        self.explosions.add(explosion)
                        
                        # 增加得分（Boss得分更高）
                        self.score += self.boss.points
                        
                        # 播放爆炸音效
                        if self.audio_manager:
                            self.audio_manager.play_explosion()
                        
                        # 移除Boss
                        self.boss.kill()
                        
                        # 重置Boss相关状态
                        self.boss = None
                        self.boss_active = False
                        
                        # 下一个Boss更强（等级+1）
                        self.boss_level += 1
                        
                        # 重置Boss出现标记（等待下一轮击杀计数）
                        self.boss_appeared = False
                        
                        # 重置击杀计数
                        self.enemies_killed = 0
                        
                        print(f"Boss已击败！下一个Boss等级: {self.boss_level}")
        
        # 敌机子弹击中玩家 - 直接游戏结束（因为只有一条命）
        if not self.player_invincible:
            hit_bullets = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
            if hit_bullets:
                # 播放受伤音效
                if self.audio_manager:
                    self.audio_manager.play_hit()
                # 直接游戏结束（战机只能有一条命）
                self._game_over()
        
        # Boss子弹击中玩家 - 直接游戏结束
        if not self.player_invincible:
            hit_boss_bullets = pygame.sprite.spritecollide(self.player, self.boss_bullets, True)
            if hit_boss_bullets:
                # 播放受伤音效
                if self.audio_manager:
                    self.audio_manager.play_hit()
                # 直接游戏结束（战机只能有一条命）
                self._game_over()
        
        # 敌机碰撞玩家 - 直接游戏结束（根据需求：敌机撞玩家或者玩家撞敌机则游戏结束）
        if not self.player_invincible:
            hit_enemies = pygame.sprite.spritecollide(self.player, self.enemies, False)
            if hit_enemies:
                for enemy in hit_enemies:
                    # 创建爆炸特效
                    explosion = Explosion(enemy.rect.centerx, enemy.rect.centery)
                    self.explosions.add(explosion)
                    
                    # 播放爆炸音效
                    if self.audio_manager:
                        self.audio_manager.play_explosion()
                    
                    # 移除敌机
                    enemy.kill()
                
                # 直接游戏结束（根据需求，战机只能有一条命）
                self._game_over()
        
        # Boss碰撞玩家 - 直接游戏结束
        if not self.player_invincible and self.boss and self.boss_active:
            if pygame.sprite.collide_rect(self.player, self.boss):
                # 创建爆炸特效
                explosion = Explosion(self.boss.rect.centerx, self.boss.rect.centery, size="large")
                self.explosions.add(explosion)
                
                # 播放爆炸音效
                if self.audio_manager:
                    self.audio_manager.play_explosion()
                
                # 直接游戏结束
                self._game_over()
        
        # 玩家拾取道具
        hit_powerups = pygame.sprite.spritecollide(self.player, self.powerups, True)
        for powerup in hit_powerups:
            self._apply_powerup(powerup)

    def _player_take_damage(self):
        """玩家受到伤害"""
        if self.player:
            self.player.health -= 1
            
            # 播放受伤音效
            if self.audio_manager:
                self.audio_manager.play_hit()
            
            # 检查玩家是否死亡
            if self.player.health <= 0:
                self._game_over()
            else:
                # 玩家进入无敌状态
                self.player_invincible = True
                self.invincible_timer = INVINCIBLE_DURATION

    def _apply_powerup(self, powerup):
        """应用道具效果"""
        # 播放道具音效
        if self.audio_manager:
            self.audio_manager.play_powerup()
        
        # 根据道具类型应用不同效果
        if powerup.type == POWERUP_TYPE_HEALTH:
            # 增加生命值
            if self.player:
                self.player.health = min(self.player.health + 1, PLAYER_MAX_HEALTH)
        
        elif powerup.type == POWERUP_TYPE_POWER:
            # 增加子弹威力
            self.player_bullet_power = min(self.player_bullet_power + 1, MAX_BULLET_POWER)
        
        elif powerup.type == POWERUP_TYPE_SHIELD:
            # 无敌时间
            self.player_invincible = True
            self.invincible_timer = INVINCIBLE_DURATION * 2  # 双倍无敌时间

    def _handle_invincible(self):
        """处理玩家无敌状态"""
        if self.player_invincible:
            self.invincible_timer -= self.clock.get_time()
            if self.invincible_timer <= 0:
                self.player_invincible = False

    def _update_level(self):
        """更新游戏等级"""
        new_level = (self.score // LEVEL_UP_SCORE) + 1
        if new_level > self.level:
            self.level = new_level
            # 等级提升音效
            if self.audio_manager:
                self.audio_manager.play_level_up()

    def _game_over(self):
        """游戏结束"""
        self.game_state = GAME_STATE_GAME_OVER
        
        # 更新最高分
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()
        
        # 播放游戏结束音效
        if self.audio_manager:
            self.audio_manager.play_game_over()

    def _restart_game(self):
        """重新开始游戏"""
        # 重置游戏状态
        self.game_state = GAME_STATE_PLAYING
        self.score = 0
        self.level = 1
        self.player_invincible = False
        self.player_bullet_power = 1
        
        # 重置Boss相关变量
        self.enemies_killed = 0
        self.boss_level = 1
        self.boss_appeared = False
        
        # 清空所有游戏对象
        self._init_game_objects()
        
        # 创建玩家
        self._create_player()
        
        # 重置计时器
        self.enemy_spawn_timer = 0
        self.powerup_spawn_timer = 0
        self.start_time = pygame.time.get_ticks()
        
        # 播放背景音乐
        if self.audio_manager:
            self.audio_manager.play_background()

    def _quit_game(self):
        """退出游戏"""
        # 保存最高分
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()
        
        # 停止音频
        if self.audio_manager:
            self.audio_manager.stop_all()
        
        # 退出Pygame
        pygame.quit()
        sys.exit()

    def _draw_menu(self):
        """绘制菜单界面"""
        # 填充背景色
        self.screen.fill(BG_COLOR)
        
        # 绘制游戏标题
        self._draw_text("飞机大战", 72, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4, center=True)
        
        # 绘制最高分
        self._draw_text(f"最高分: {self.high_score}", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, center=True)
        
        # 绘制操作说明
        self._draw_text("操作说明:", 28, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20, center=True)
        self._draw_text("方向键/鼠标移动 - 控制飞机", 24, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60, center=True)
        self._draw_text("鼠标点击/空格键 - 发射子弹", 24, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 90, center=True)
        self._draw_text("P键 - 暂停/继续游戏", 24, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120, center=True)
        self._draw_text("ESC键 - 退出游戏", 24, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150, center=True)
        
        # 绘制开始提示
        self._draw_text("点击鼠标或按空格键开始游戏", 28, YELLOW, SCREEN_WIDTH // 2, SCREEN_HEIGHT * 3 // 4, center=True)

    def _draw_game(self):
        """绘制游戏界面"""
        # 填充背景色
        self.screen.fill(BG_COLOR)
        
        # 绘制玩家飞机（如果存在）
        if self.player:
            # 无敌状态下闪烁显示
            if self.player_invincible:
                # 每帧切换显示状态，实现闪烁效果
                if pygame.time.get_ticks() % 200 < 100:
                    self.screen.blit(self.player.image, self.player.rect)
            else:
                self.screen.blit(self.player.image, self.player.rect)
        
        # 绘制玩家子弹
        self.player_bullets.draw(self.screen)
        
        # 绘制敌机
        self.enemies.draw(self.screen)
        
        # 绘制Boss（如果存在）
        if self.boss and self.boss_active:
            self.screen.blit(self.boss.image, self.boss.rect)
        
        # 绘制敌机子弹
        self.enemy_bullets.draw(self.screen)
        
        # 绘制Boss子弹
        self.boss_bullets.draw(self.screen)
        
        # 绘制道具
        self.powerups.draw(self.screen)
        
        # 绘制爆炸特效
        self.explosions.draw(self.screen)
        
        # 绘制Boss血量条（如果Boss存在）
        if self.boss and self.boss_active:
            self._draw_boss_health_bar()
        
        # 绘制游戏信息
        self._draw_game_info()

    def _draw_boss_health_bar(self):
        """绘制Boss血量条"""
        if not self.boss:
            return
        
        # 获取Boss血量信息
        health_info = self.boss.get_health_bar_info()
        current_health = health_info["current"]
        max_health = health_info["max"]
        health_percentage = health_info["percentage"]
        boss_level = health_info["level"]
        
        # 血量条位置（屏幕顶部中央）
        bar_x = (SCREEN_WIDTH - BOSS_HEALTH_BAR_WIDTH) // 2
        bar_y = BOSS_HEALTH_BAR_Y
        
        # 绘制血量条背景
        pygame.draw.rect(
            self.screen,
            BOSS_HEALTH_BAR_BG_COLOR,
            [bar_x, bar_y, BOSS_HEALTH_BAR_WIDTH, BOSS_HEALTH_BAR_HEIGHT]
        )
        
        # 绘制血量条前景（根据当前血量）
        bar_width = int(BOSS_HEALTH_BAR_WIDTH * health_percentage)
        pygame.draw.rect(
            self.screen,
            BOSS_HEALTH_BAR_FG_COLOR,
            [bar_x, bar_y, bar_width, BOSS_HEALTH_BAR_HEIGHT]
        )
        
        # 绘制血量条边框
        pygame.draw.rect(
            self.screen,
            BOSS_HEALTH_BAR_BORDER_COLOR,
            [bar_x, bar_y, BOSS_HEALTH_BAR_WIDTH, BOSS_HEALTH_BAR_HEIGHT],
            2  # 边框宽度
        )
        
        # 绘制Boss等级和血量文字
        boss_text = f"Boss Lv.{boss_level} - {current_health}/{max_health}"
        text_x = bar_x + BOSS_HEALTH_BAR_WIDTH // 2
        text_y = bar_y + BOSS_HEALTH_BAR_HEIGHT + 5
        
        self._draw_text(boss_text, 20, WHITE, text_x, text_y, center=True)

    def _draw_game_info(self):
        """绘制游戏信息（得分、血量、等级等）"""
        # 绘制得分
        self._draw_text(f"得分: {self.score}", 28, WHITE, 10, 10)
        
        # 绘制等级
        self._draw_text(f"等级: {self.level}", 28, WHITE, 10, 50)
        
        # 绘制血量
        if self.player:
            self._draw_text(f"血量: {self.player.health}/{PLAYER_MAX_HEALTH}", 28, WHITE, 10, 90)
        
        # 绘制子弹威力
        self._draw_text(f"子弹威力: {self.player_bullet_power}", 28, WHITE, 10, 130)
        
        # 绘制击杀计数（用于触发Boss）
        if not self.boss_active:
            remaining = ENEMIES_TO_KILL_FOR_BOSS - self.enemies_killed
            if remaining > 0:
                self._draw_text(f"击杀: {self.enemies_killed}/{ENEMIES_TO_KILL_FOR_BOSS} (剩余: {remaining})", 24, YELLOW, 10, 170)
            else:
                self._draw_text("Boss即将出现!", 24, RED, 10, 170)
        
        # 绘制无敌状态提示
        if self.player_invincible:
            self._draw_text("无敌状态!", 36, YELLOW, SCREEN_WIDTH // 2, 30, center=True)

    def _draw_paused(self):
        """绘制暂停界面"""
        # 先绘制游戏界面
        self._draw_game()
        
        # 绘制半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 绘制暂停文本
        self._draw_text("游戏暂停", 72, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, center=True)
        self._draw_text("按P键继续游戏", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20, center=True)

    def _draw_game_over(self):
        """绘制游戏结束界面"""
        # 填充背景色
        self.screen.fill(BG_COLOR)
        
        # 绘制游戏结束文本
        self._draw_text("游戏结束", 72, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4, center=True)
        
        # 绘制最终得分
        self._draw_text(f"最终得分: {self.score}", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, center=True)
        
        # 绘制最高得分
        if self.score == self.high_score and self.score > 0:
            self._draw_text("新纪录!", 36, YELLOW, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100, center=True)
        self._draw_text(f"最高分: {self.high_score}", 36, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10, center=True)
        
        # 绘制重新开始提示
        self._draw_text("点击鼠标或按空格键重新开始", 28, YELLOW, SCREEN_WIDTH // 2, SCREEN_HEIGHT * 3 // 4, center=True)

    def run(self):
        """游戏主循环"""
        print("飞机大战游戏启动...")
        print(f"游戏窗口大小: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        print(f"按ESC键退出游戏，按P键暂停/继续游戏")
        
        # 游戏主循环
        while True:
            try:
                # 处理事件
                self._handle_events()
                
                # 更新游戏状态
                self._update_game()
                
                # 绘制游戏界面
                if self.game_state == GAME_STATE_MENU:
                    self._draw_menu()
                elif self.game_state == GAME_STATE_PLAYING:
                    self._draw_game()
                elif self.game_state == GAME_STATE_PAUSED:
                    self._draw_paused()
                elif self.game_state == GAME_STATE_GAME_OVER:
                    self._draw_game_over()
                
                # 更新显示
                pygame.display.flip()
                
                # 控制游戏帧率
                self.clock.tick(FPS)
                
            except Exception as e:
                print(f"游戏运行错误: {e}")
                import traceback
                traceback.print_exc()
                
                # 尝试继续游戏或者退出
                try:
                    # 显示错误信息
                    self.screen.fill(BG_COLOR)
                    self._draw_text(f"游戏错误: {e}", 28, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, center=True)
                    self._draw_text("按空格键重新开始或ESC键退出", 28, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20, center=True)
                    pygame.display.flip()
                    
                    # 等待用户输入
                    waiting = True
                    while waiting:
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                self._quit_game()
                            elif event.type == pygame.KEYDOWN:
                                if event.key == pygame.K_ESCAPE:
                                    self._quit_game()
                                elif event.key == pygame.K_SPACE:
                                    self._restart_game()
                                    waiting = False
                                    
                except Exception as e2:
                    print(f"错误处理失败: {e2}")
                    self._quit_game()


if __name__ == "__main__":
    try:
        # 创建游戏实例并运行
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
