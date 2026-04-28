#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boss敌机类
实现Boss的移动、射击、血量显示等功能
Boss具有高血量、高射击频率、不会飞走等特性
"""

import pygame
import random
from config import *


class Boss(pygame.sprite.Sprite):
    """Boss敌机类，继承自pygame.sprite.Sprite"""

    def __init__(self, level=1):
        """
        初始化Boss
        参数:
            level: Boss等级，从1开始，每消灭一个Boss，下一个Boss等级+1
        """
        # 调用父类构造函数
        super().__init__()

        # Boss等级
        self.level = level

        # 设置Boss属性
        self.width = BOSS_BASE_WIDTH
        self.height = BOSS_BASE_HEIGHT

        # 根据等级计算属性（等级越高越强）
        # 生命值
        self.max_health = BOSS_BASE_HEALTH + (level - 1) * BOSS_HEALTH_INCREASE_PER_LEVEL
        self.health = self.max_health

        # 射击概率
        self.shoot_probability = BOSS_BASE_SHOOT_PROBABILITY + (level - 1) * BOSS_SHOOT_PROBABILITY_INCREASE

        # 移动速度
        self.move_speed = BOSS_MOVE_SPEED + (level - 1) * BOSS_SPEED_INCREASE

        # 得分
        self.points = BOSS_BASE_POINTS * level

        # 创建Boss图像
        self.image = self._create_boss_image()

        # 获取Boss矩形区域
        self.rect = self.image.get_rect()

        # 设置初始位置（屏幕顶部中央）
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.y = BOSS_Y_POSITION

        # 移动方向（左右移动）
        self.direction_x = random.choice([-1, 1])  # -1表示向左，1表示向右

        # 射击模式（用于不同的射击方式）
        self.shoot_pattern = 0
        self.pattern_timer = 0

        # 状态标志
        self.is_active = True
        self.is_dying = False

    def _create_boss_image(self):
        """
        创建Boss图像
        返回：pygame.Surface对象
        """
        # 创建一个透明背景的Surface
        image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # 绘制Boss主体
        # Boss颜色：BOSS_COLOR（深红色）
        # 主体形状：复杂的多边形
        pygame.draw.polygon(image, BOSS_COLOR, [
            (self.width // 2, 0),  # 顶部中点
            (self.width - 10, self.height // 4),  # 右上
            (self.width, self.height // 2),  # 右中
            (self.width - 10, self.height * 3 // 4),  # 右下
            (self.width // 2, self.height),  # 底部中点
            (10, self.height * 3 // 4),  # 左下
            (0, self.height // 2),  # 左中
            (10, self.height // 4),  # 左上
        ])

        # 绘制Boss机翼
        wing_color = tuple(max(c - 20, 0) for c in BOSS_COLOR)
        # 右机翼
        pygame.draw.polygon(image, wing_color, [
            (self.width // 2, self.height // 3),  # 中点
            (self.width, self.height // 4),  # 右
            (self.width // 2, self.height // 6),  # 上
        ])
        # 左机翼
        pygame.draw.polygon(image, wing_color, [
            (self.width // 2, self.height // 3),  # 中点
            (0, self.height // 4),  # 左
            (self.width // 2, self.height // 6),  # 上
        ])

        # 绘制Boss核心（多个亮红色椭圆形）
        core_color = BOSS_HIGHLIGHT_COLOR
        # 主核心
        pygame.draw.ellipse(image, core_color, [
            self.width // 3,  # x坐标
            self.height // 4,  # y坐标
            self.width // 3,  # 宽度
            self.height // 3   # 高度
        ])

        # 副核心1（左）
        pygame.draw.ellipse(image, core_color, [
            self.width // 6,  # x坐标
            self.height // 2,  # y坐标
            self.width // 6,  # 宽度
            self.height // 5   # 高度
        ])

        # 副核心2（右）
        pygame.draw.ellipse(image, core_color, [
            self.width * 2 // 3,  # x坐标
            self.height // 2,  # y坐标
            self.width // 6,  # 宽度
            self.height // 5   # 高度
        ])

        # 绘制武器发射口（底部多个）
        gun_color = (100, 100, 100)  # 灰色
        # 左发射口
        pygame.draw.rect(image, gun_color, [
            self.width // 4,  # x坐标
            self.height - 15,  # y坐标
            15,  # 宽度
            15   # 高度
        ])
        # 中发射口
        pygame.draw.rect(image, gun_color, [
            self.width // 2 - 7,  # x坐标
            self.height - 20,  # y坐标
            14,  # 宽度
            20   # 高度
        ])
        # 右发射口
        pygame.draw.rect(image, gun_color, [
            self.width * 3 // 4 - 15,  # x坐标
            self.height - 15,  # y坐标
            15,  # 宽度
            15   # 高度
        ])

        # 绘制装饰线条
        decor_color = (255, 200, 200)
        # 顶部装饰线
        pygame.draw.line(image, decor_color,
                        (self.width // 4, self.height // 6),
                        (self.width * 3 // 4, self.height // 6), 2)
        # 中部装饰线
        pygame.draw.line(image, decor_color,
                        (self.width // 5, self.height // 2),
                        (self.width * 4 // 5, self.height // 2), 2)

        return image

    def update(self):
        """更新Boss状态，处理移动和边界检测"""
        # 如果Boss正在死亡，不进行更新
        if not self.is_active or self.is_dying:
            return

        # 水平移动（左右移动）
        self.rect.x += self.direction_x * self.move_speed

        # 边界检测，碰到边界时反转方向
        if self.rect.left <= 0:
            self.rect.left = 0
            self.direction_x = 1  # 改为向右移动
        elif self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.direction_x = -1  # 改为向左移动

        # 更新射击模式计时器
        self.pattern_timer += 1
        if self.pattern_timer >= 180:  # 每3秒切换一次射击模式（60FPS * 3秒）
            self.pattern_timer = 0
            self.shoot_pattern = (self.shoot_pattern + 1) % 3  # 3种射击模式

    def shoot(self):
        """
        Boss射击 - 根据当前射击模式发射不同的子弹
        返回:
            list: 子弹列表
        """
        bullets = []

        # 根据射击模式发射不同的子弹
        if self.shoot_pattern == 0:
            # 模式1：三发子弹（左、中、右）
            # 左发射口
            bullet_left = BulletBoss(
                self.rect.left + self.width // 4,
                self.rect.bottom,
                BOSS_BULLET_SPEED
            )
            bullets.append(bullet_left)

            # 中发射口
            bullet_mid = BulletBoss(
                self.rect.centerx,
                self.rect.bottom,
                BOSS_BULLET_SPEED
            )
            bullets.append(bullet_mid)

            # 右发射口
            bullet_right = BulletBoss(
                self.rect.left + self.width * 3 // 4,
                self.rect.bottom,
                BOSS_BULLET_SPEED
            )
            bullets.append(bullet_right)

        elif self.shoot_pattern == 1:
            # 模式2：散射（5发子弹，不同角度）
            angles = [-2, -1, 0, 1, 2]  # 角度偏移（简单实现为水平偏移）
            for angle in angles:
                bullet = BulletBoss(
                    self.rect.centerx + angle * 15,
                    self.rect.bottom,
                    BOSS_BULLET_SPEED,
                    horizontal_offset=angle * 0.5  # 水平偏移
                )
                bullets.append(bullet)

        elif self.shoot_pattern == 2:
            # 模式3：快速连射（单发但高频率）
            bullet = BulletBoss(
                self.rect.centerx,
                self.rect.bottom,
                BOSS_BULLET_SPEED * 1.2  # 稍微快一点
            )
            bullets.append(bullet)

        return bullets

    def can_shoot(self):
        """
        检查Boss是否可以射击
        返回:
            bool: 如果可以射击返回True，否则返回False
        """
        # 根据射击模式调整射击概率
        if self.shoot_pattern == 2:
            # 模式3：快速连射，概率更高
            adjusted_probability = self.shoot_probability * 1.5
        else:
            adjusted_probability = self.shoot_probability

        return random.random() < adjusted_probability

    def take_damage(self, damage=1):
        """
        Boss受到伤害
        参数:
            damage: 伤害值，默认为1
        返回:
            bool: 如果Boss被摧毁返回True，否则返回False
        """
        self.health -= damage

        # 检查是否被摧毁
        if self.health <= 0:
            self.health = 0
            self.is_dying = True
            return True  # 被摧毁

        return False  # 未被摧毁

    def get_health_percentage(self):
        """
        获取当前生命值百分比
        返回:
            float: 生命值百分比（0.0 - 1.0）
        """
        return self.health / self.max_health

    def get_health_bar_info(self):
        """
        获取血量条显示信息
        返回:
            dict: 包含血量条信息的字典
        """
        return {
            "current": self.health,
            "max": self.max_health,
            "percentage": self.get_health_percentage(),
            "level": self.level
        }

    def kill(self):
        """
        销毁Boss
        """
        self.is_active = False
        super().kill()

    def reset(self):
        """重置Boss状态"""
        # 重置位置
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.y = BOSS_Y_POSITION

        # 重置生命值
        self.health = self.max_health

        # 重置移动方向
        self.direction_x = random.choice([-1, 1])

        # 重置状态
        self.is_active = True
        self.is_dying = False

        # 重置射击模式
        self.shoot_pattern = 0
        self.pattern_timer = 0


class BulletBoss(pygame.sprite.Sprite):
    """Boss子弹类"""

    def __init__(self, x, y, speed, horizontal_offset=0):
        """
        初始化Boss子弹
        参数:
            x: 子弹初始X坐标
            y: 子弹初始Y坐标
            speed: 子弹速度
            horizontal_offset: 水平偏移（用于散射）
        """
        # 调用父类构造函数
        super().__init__()

        # 设置子弹属性
        self.width = 8
        self.height = 12
        self.speed = speed
        self.horizontal_offset = horizontal_offset  # 水平偏移量

        # 创建子弹图像
        self.image = self._create_bullet_image()

        # 获取子弹矩形区域
        self.rect = self.image.get_rect()

        # 设置初始位置
        self.rect.centerx = x
        self.rect.centery = y

    def _create_bullet_image(self):
        """
        创建Boss子弹图像
        返回：pygame.Surface对象
        """
        # 创建一个透明背景的Surface
        image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # 绘制子弹（深红色椭圆形）
        bullet_color = (200, 0, 0)
        pygame.draw.ellipse(image, bullet_color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 绘制核心（亮红色）
        core_color = (255, 50, 50)
        pygame.draw.ellipse(image, core_color, [
            self.width // 4,  # x坐标
            self.height // 4,  # y坐标
            self.width // 2,  # 宽度
            self.height // 2  # 高度
        ])

        return image

    def update(self):
        """更新子弹状态，处理移动"""
        # 垂直移动（向下）
        self.rect.y += self.speed

        # 水平偏移（用于散射）
        if self.horizontal_offset != 0:
            self.rect.x += self.horizontal_offset

        # 边界检测：如果子弹移出屏幕底部，则销毁
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

        # 水平边界检测：如果子弹移出屏幕左右两侧，则销毁
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()
