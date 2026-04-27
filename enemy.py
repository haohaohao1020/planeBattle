#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
敌机类
支持不同类型的敌机（不同速度、不同血量），自动向下移动、发射子弹
"""

import pygame
import random
from config import *


class Enemy(pygame.sprite.Sprite):
    """敌机类，继承自pygame.sprite.Sprite"""

    def __init__(self, enemy_type, base_speed=1):
        """
        初始化敌机
        参数:
            enemy_type: 敌机类型字典，包含颜色、大小、速度倍数、生命值、得分等信息
            base_speed: 基础速度，会根据敌机类型进行调整
        """
        # 调用父类构造函数
        super().__init__()

        # 保存敌机类型信息
        self.type_info = enemy_type
        self.name = enemy_type.get("name", "small")

        # 设置敌机属性
        self.width = enemy_type.get("width", 30)
        self.height = enemy_type.get("height", 30)
        self.color = enemy_type.get("color", RED)
        self.health = enemy_type.get("health", 1)
        self.max_health = self.health  # 最大生命值
        self.points = enemy_type.get("points", 100)  # 击毁得分
        self.shoot_probability = enemy_type.get("shoot_probability", 0.002)

        # 计算实际速度（基础速度 * 速度倍数）
        speed_multiplier = enemy_type.get("speed_multiplier", 1.0)
        self.speed = base_speed * speed_multiplier

        # 创建敌机图像
        self.image = self._create_enemy_image()

        # 获取敌机矩形区域
        self.rect = self.image.get_rect()

        # 设置初始位置（默认在屏幕上方随机位置，稍后会在主逻辑中设置）
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.rect.y = -self.height

        # 移动方向标记（主要是向下移动）
        self.direction_x = 0  # 水平方向移动（0表示不移动，正值向右，负值向左）
        self.direction_y = 1  # 垂直方向移动（1表示向下）

        # 随机决定是否左右移动（增加游戏难度）
        if random.random() < 0.3:  # 30%的概率左右移动
            self.direction_x = random.choice([-1, 1])  # 随机选择左或右
            self.horizontal_speed = random.uniform(0.5, 1.5)  # 水平移动速度

        # 射击计时器（用于控制射击频率）
        self.shoot_timer = 0
        self.shoot_cooldown = 0  # 射击冷却时间

    def _create_enemy_image(self):
        """
        创建敌机图像
        返回：pygame.Surface对象
        """
        # 创建一个透明背景的Surface
        image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # 根据敌机类型绘制不同形状
        if self.name == "small":
            # 小型敌机：简单的三角形/火箭形状
            self._draw_small_enemy(image)
        elif self.name == "medium":
            # 中型敌机：稍微复杂的形状
            self._draw_medium_enemy(image)
        elif self.name == "large":
            # 大型敌机：复杂的形状
            self._draw_large_enemy(image)
        else:
            # 默认形状
            self._draw_default_enemy(image)

        return image

    def _draw_small_enemy(self, image):
        """绘制小型敌机"""
        # 主体：向下的三角形（因为敌机是向下移动的）
        pygame.draw.polygon(image, self.color, [
            (self.width // 2, self.height),  # 底部中点（向下移动时的"前"端）
            (0, 0),  # 左上角
            (self.width, 0)  # 右上角
        ])

        # 驾驶舱/核心（亮一点的颜色）
        core_color = tuple(min(c + 50, 255) for c in self.color)
        pygame.draw.ellipse(image, core_color, [
            self.width // 4,  # x坐标
            self.height // 4,  # y坐标
            self.width // 2,  # 宽度
            self.height // 3   # 高度
        ])

    def _draw_medium_enemy(self, image):
        """绘制中型敌机"""
        # 主体：梯形
        pygame.draw.polygon(image, self.color, [
            (self.width // 2, self.height),  # 底部中点
            (self.width - 5, 0),  # 右上角
            (5, 0)  # 左上角
        ])

        # 机翼
        wing_color = tuple(max(c - 30, 0) for c in self.color)
        pygame.draw.polygon(image, wing_color, [
            (self.width // 2, self.height // 2),  # 中点
            (self.width, 0),  # 右上角
            (self.width // 2, 0)  # 顶部中点
        ])

        pygame.draw.polygon(image, wing_color, [
            (self.width // 2, self.height // 2),  # 中点
            (0, 0),  # 左上角
            (self.width // 2, 0)  # 顶部中点
        ])

        # 驾驶舱/核心
        core_color = tuple(min(c + 50, 255) for c in self.color)
        pygame.draw.ellipse(image, core_color, [
            self.width // 3,  # x坐标
            self.height // 3,  # y坐标
            self.width // 3,  # 宽度
            self.height // 3   # 高度
        ])

    def _draw_large_enemy(self, image):
        """绘制大型敌机"""
        # 主体：复杂的多边形
        pygame.draw.polygon(image, self.color, [
            (self.width // 2, self.height),  # 底部中点
            (self.width - 10, self.height * 3 // 4),  # 右下
            (self.width, self.height // 4),  # 右中
            (self.width - 10, 0),  # 右上
            (10, 0),  # 左上
            (0, self.height // 4),  # 左中
            (10, self.height * 3 // 4)  # 左下
        ])

        # 机翼
        wing_color = tuple(max(c - 40, 0) for c in self.color)
        # 右机翼
        pygame.draw.polygon(image, wing_color, [
            (self.width // 2, self.height // 2),  # 中点
            (self.width, self.height // 3),  # 右
            (self.width // 2, self.height // 3)  # 顶部中点
        ])
        # 左机翼
        pygame.draw.polygon(image, wing_color, [
            (self.width // 2, self.height // 2),  # 中点
            (0, self.height // 3),  # 左
            (self.width // 2, self.height // 3)  # 顶部中点
        ])

        # 驾驶舱/核心（多个）
        core_color = tuple(min(c + 60, 255) for c in self.color)
        # 主核心
        pygame.draw.ellipse(image, core_color, [
            self.width // 3,  # x坐标
            self.height // 4,  # y坐标
            self.width // 3,  # 宽度
            self.height // 4   # 高度
        ])
        # 副核心1
        pygame.draw.ellipse(image, core_color, [
            self.width // 6,  # x坐标
            self.height // 2,  # y坐标
            self.width // 6,  # 宽度
            self.height // 6   # 高度
        ])
        # 副核心2
        pygame.draw.ellipse(image, core_color, [
            self.width * 2 // 3,  # x坐标
            self.height // 2,  # y坐标
            self.width // 6,  # 宽度
            self.height // 6   # 高度
        ])

    def _draw_default_enemy(self, image):
        """绘制默认敌机形状"""
        # 简单的矩形
        pygame.draw.rect(image, self.color, [0, 0, self.width, self.height])

        # 核心
        core_color = tuple(min(c + 50, 255) for c in self.color)
        pygame.draw.ellipse(image, core_color, [
            self.width // 4,  # x坐标
            self.height // 4,  # y坐标
            self.width // 2,  # 宽度
            self.height // 2   # 高度
        ])

    def update(self):
        """更新敌机状态，处理移动和边界检测"""
        # 垂直移动（向下）
        self.rect.y += self.speed * self.direction_y

        # 水平移动（如果有的话）
        if self.direction_x != 0:
            self.rect.x += self.horizontal_speed * self.direction_x

            # 水平边界检测（碰到边界时反弹）
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.direction_x *= -1  # 反转方向

        # 检查是否移出屏幕底部
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()  # 从所有精灵组中移除

    def take_damage(self, damage=1):
        """
        敌机受到伤害
        参数:
            damage: 伤害值，默认为1
        返回:
            bool: 如果敌机被摧毁返回True，否则返回False
        """
        self.health -= damage

        # 检查是否被摧毁
        if self.health <= 0:
            self.health = 0
            return True  # 被摧毁

        return False  # 未被摧毁

    def can_shoot(self):
        """
        检查敌机是否可以射击
        返回:
            bool: 如果可以射击返回True，否则返回False
        """
        # 随机概率射击
        if random.random() < self.shoot_probability:
            return True

        return False

    def get_health_percentage(self):
        """
        获取当前生命值百分比
        返回:
            float: 生命值百分比（0.0 - 1.0）
        """
        return self.health / self.max_health

    def reset(self):
        """重置敌机状态"""
        # 重置位置
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.rect.y = -self.height

        # 重置生命值
        self.health = self.max_health

        # 重置移动方向
        self.direction_y = 1

        # 重新决定是否左右移动
        if random.random() < 0.3:
            self.direction_x = random.choice([-1, 1])
            self.horizontal_speed = random.uniform(0.5, 1.5)
        else:
            self.direction_x = 0
