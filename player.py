#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
玩家飞机类
支持鼠标和键盘控制，具有生命值和移动功能
"""

import pygame
from config import *


class Player(pygame.sprite.Sprite):
    """玩家飞机类，继承自pygame.sprite.Sprite"""

    def __init__(self):
        """初始化玩家飞机"""
        # 调用父类构造函数
        super().__init__()

        # 设置飞机属性
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.speed = PLAYER_SPEED
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH

        # 创建飞机图像
        self.image = self._create_plane_image()

        # 获取飞机矩形区域
        self.rect = self.image.get_rect()

        # 设置初始位置（默认在屏幕底部中央）
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 50

        # 移动状态标志
        self.moving_left = False
        self.moving_right = False
        self.moving_up = False
        self.moving_down = False

    def _create_plane_image(self):
        """
        创建玩家飞机图像
        返回：pygame.Surface对象
        """
        # 创建一个透明背景的Surface
        image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # 绘制飞机主体（梯形，底部宽，顶部窄）
        # 飞机颜色：PLAYER_COLOR（蓝色）
        pygame.draw.polygon(image, PLAYER_COLOR, [
            (self.width // 2, 0),  # 顶部中点
            (self.width - 5, self.height),  # 右下角
            (5, self.height)  # 左下角
        ])

        # 绘制飞机机翼
        pygame.draw.polygon(image, PLAYER_COLOR, [
            (self.width // 2, self.height // 2),  # 中点
            (self.width, self.height),  # 右下角
            (self.width // 2, self.height)  # 底部中点
        ])

        pygame.draw.polygon(image, PLAYER_COLOR, [
            (self.width // 2, self.height // 2),  # 中点
            (0, self.height),  # 左下角
            (self.width // 2, self.height)  # 底部中点
        ])

        # 绘制驾驶舱（亮蓝色椭圆形）
        cockpit_color = (100, 200, 255)  # 亮蓝色
        pygame.draw.ellipse(image, cockpit_color, [
            self.width // 4,  # x坐标
            self.height // 4,  # y坐标
            self.width // 2,  # 宽度
            self.height // 3   # 高度
        ])

        # 绘制飞机尾焰（红色渐变效果，用多个矩形模拟）
        # 第一层（最亮）
        flame_color1 = (255, 200, 100)
        pygame.draw.rect(image, flame_color1, [
            self.width // 2 - 8,  # x坐标
            self.height - 5,  # y坐标
            16,  # 宽度
            10   # 高度
        ])

        # 第二层
        flame_color2 = (255, 150, 50)
        pygame.draw.rect(image, flame_color2, [
            self.width // 2 - 6,  # x坐标
            self.height,  # y坐标
            12,  # 宽度
            8   # 高度
        ])

        # 第三层（最暗）
        flame_color3 = (255, 100, 0)
        pygame.draw.rect(image, flame_color3, [
            self.width // 2 - 4,  # x坐标
            self.height + 3,  # y坐标
            8,  # 宽度
            5   # 高度
        ])

        return image

    def update(self):
        """更新玩家飞机状态，处理移动和边界检测"""
        # 检测当前使用的输入方式
        keyboard_active = self._is_keyboard_active()
        mouse_drag_active = self._is_mouse_drag_active()

        # 处理移动 - 两种方式可以共存，但避免冲突
        if keyboard_active and not mouse_drag_active:
            # 只使用键盘控制
            self._handle_keyboard_movement()
        elif mouse_drag_active:
            # 只使用鼠标拖拽控制
            self._handle_mouse_drag()
        else:
            # 都没有使用，不移动
            pass

        # 边界检测，确保飞机不会飞出屏幕
        self._check_boundaries()

    def _is_keyboard_active(self):
        """检测是否有方向键或WASD被按下"""
        keys = pygame.key.get_pressed()
        return (keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or
                keys[pygame.K_UP] or keys[pygame.K_DOWN] or
                keys[pygame.K_a] or keys[pygame.K_d] or
                keys[pygame.K_w] or keys[pygame.K_s])

    def _is_mouse_drag_active(self):
        """检测是否按住鼠标左键（拖拽模式）"""
        return pygame.mouse.get_pressed()[0]

    def _handle_mouse_drag(self):
        """处理鼠标拖拽移动 - 按住鼠标左键时飞机跟随鼠标"""
        # 获取鼠标位置
        mouse_x, mouse_y = pygame.mouse.get_pos()

        # 计算飞机中心到鼠标位置的距离
        dx = mouse_x - self.rect.centerx
        dy = mouse_y - self.rect.centery

        # 计算距离
        distance = (dx ** 2 + dy ** 2) ** 0.5

        # 设置一个最小跟随距离，避免飞机在鼠标附近抖动
        min_follow_distance = 2

        # 只有当距离大于最小距离时才移动
        if distance > min_follow_distance:
            # 使用平滑跟随算法
            if distance > self.speed:
                # 计算移动方向
                move_x = (dx / distance) * self.speed
                move_y = (dy / distance) * self.speed

                # 更新位置
                self.rect.x += move_x
                self.rect.y += move_y
            else:
                # 如果距离很小，直接移动到鼠标位置
                self.rect.centerx = mouse_x
                self.rect.centery = mouse_y

    def _handle_keyboard_movement(self):
        """处理键盘移动事件 - 支持WASD和方向键"""
        # 获取当前按下的所有键
        keys = pygame.key.get_pressed()

        # 计算移动方向向量
        move_x = 0
        move_y = 0

        # 左方向键或A键
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x -= 1

        # 右方向键或D键
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x += 1

        # 上方向键或W键
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_y -= 1

        # 下方向键或S键
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_y += 1

        # 如果同时按下多个方向键（如斜向移动），需要归一化速度
        # 避免斜向移动速度比单方向快
        if move_x != 0 and move_y != 0:
            # 斜向移动时，速度需要乘以 1/√2 ≈ 0.707
            # 这样才能保证斜向移动的速度与单方向相同
            diagonal_speed = self.speed * 0.707
            self.rect.x += move_x * diagonal_speed
            self.rect.y += move_y * diagonal_speed
        elif move_x != 0 or move_y != 0:
            # 单方向移动
            self.rect.x += move_x * self.speed
            self.rect.y += move_y * self.speed

    def _check_boundaries(self):
        """边界检测，确保飞机不会飞出屏幕"""
        # 左边界
        if self.rect.left < 0:
            self.rect.left = 0

        # 右边界
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

        # 上边界
        if self.rect.top < 0:
            self.rect.top = 0

        # 下边界
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

    def take_damage(self, damage=1):
        """
        玩家受到伤害
        参数:
            damage: 伤害值，默认为1
        返回:
            bool: 如果玩家死亡返回True，否则返回False
        """
        self.health -= damage

        # 检查是否死亡
        if self.health <= 0:
            self.health = 0
            return True  # 死亡

        return False  # 未死亡

    def heal(self, amount=1):
        """
        玩家恢复生命值
        参数:
            amount: 恢复的生命值数量，默认为1
        """
        self.health = min(self.health + amount, self.max_health)

    def get_health_percentage(self):
        """
        获取当前生命值百分比
        返回:
            float: 生命值百分比（0.0 - 1.0）
        """
        return self.health / self.max_health

    def reset(self):
        """重置玩家飞机状态"""
        # 重置位置
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 50

        # 重置生命值
        self.health = self.max_health

        # 重置移动状态
        self.moving_left = False
        self.moving_right = False
        self.moving_up = False
        self.moving_down = False
