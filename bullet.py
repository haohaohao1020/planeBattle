#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
子弹类
支持玩家子弹和敌机子弹两种类型，具有不同的颜色、速度和方向
"""

import pygame
from config import *


class Bullet(pygame.sprite.Sprite):
    """子弹类，继承自pygame.sprite.Sprite"""

    def __init__(self, x, y, bullet_type, damage=1):
        """
        初始化子弹
        参数:
            x: 子弹初始X坐标
            y: 子弹初始Y坐标
            bullet_type: 子弹类型（BULLET_TYPE_PLAYER 或 BULLET_TYPE_ENEMY）
            damage: 子弹伤害值，默认为1
        """
        # 调用父类构造函数
        super().__init__()

        # 保存子弹属性
        self.bullet_type = bullet_type
        self.damage = damage

        # 根据子弹类型设置不同的属性
        if bullet_type == BULLET_TYPE_PLAYER:
            # 玩家子弹：向上移动，黄色
            self.width = PLAYER_BULLET_WIDTH
            self.height = PLAYER_BULLET_HEIGHT
            self.color = PLAYER_BULLET_COLOR
            self.speed = PLAYER_BULLET_SPEED
            self.direction = -1  # 向上移动（Y坐标减小）
        else:
            # 敌机子弹：向下移动，红色
            self.width = ENEMY_BULLET_WIDTH
            self.height = ENEMY_BULLET_HEIGHT
            self.color = ENEMY_BULLET_COLOR
            self.speed = ENEMY_BULLET_SPEED
            self.direction = 1  # 向下移动（Y坐标增大）

        # 创建子弹图像
        self.image = self._create_bullet_image()

        # 获取子弹矩形区域
        self.rect = self.image.get_rect()

        # 设置初始位置
        self.rect.centerx = x
        self.rect.centery = y

        # 记录子弹是否处于活动状态
        self.active = True

    def _create_bullet_image(self):
        """
        创建子弹图像
        返回：pygame.Surface对象
        """
        # 创建一个透明背景的Surface
        image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # 根据子弹类型绘制不同形状
        if self.bullet_type == BULLET_TYPE_PLAYER:
            # 玩家子弹：细长的椭圆形，向上移动
            self._draw_player_bullet(image)
        else:
            # 敌机子弹：圆形或椭圆形，向下移动
            self._draw_enemy_bullet(image)

        return image

    def _draw_player_bullet(self, image):
        """绘制玩家子弹"""
        # 主体：细长的椭圆形
        pygame.draw.ellipse(image, self.color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 添加光晕效果（更亮的核心）
        core_color = tuple(min(c + 80, 255) for c in self.color)
        pygame.draw.ellipse(image, core_color, [
            self.width // 4,  # x坐标
            self.height // 6,  # y坐标
            self.width // 2,  # 宽度
            self.height * 2 // 3  # 高度
        ])

        # 如果是向上移动的子弹，添加尾焰效果
        if self.direction == -1:
            # 尾焰：子弹底部的渐变效果
            flame_color1 = tuple(max(c - 30, 0) for c in self.color)
            flame_color2 = tuple(max(c - 60, 0) for c in self.color)

            # 第一层尾焰
            pygame.draw.rect(image, flame_color1, [
                self.width // 3,  # x坐标
                self.height - 2,  # y坐标
                self.width // 3,  # 宽度
                4  # 高度
            ])

            # 第二层尾焰
            pygame.draw.rect(image, flame_color2, [
                self.width // 4,  # x坐标
                self.height + 1,  # y坐标
                self.width // 2,  # 宽度
                3  # 高度
            ])

    def _draw_enemy_bullet(self, image):
        """绘制敌机子弹"""
        # 主体：圆形或椭圆形
        pygame.draw.ellipse(image, self.color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 添加光晕效果（更亮的核心）
        core_color = tuple(min(c + 60, 255) for c in self.color)
        pygame.draw.ellipse(image, core_color, [
            self.width // 4,  # x坐标
            self.height // 4,  # y坐标
            self.width // 2,  # 宽度
            self.height // 2  # 高度
        ])

        # 如果是向下移动的子弹，添加尾焰效果
        if self.direction == 1:
            # 尾焰：子弹顶部的渐变效果
            flame_color1 = tuple(max(c - 30, 0) for c in self.color)
            flame_color2 = tuple(max(c - 60, 0) for c in self.color)

            # 第一层尾焰
            pygame.draw.rect(image, flame_color1, [
                self.width // 3,  # x坐标
                -2,  # y坐标
                self.width // 3,  # 宽度
                4  # 高度
            ])

            # 第二层尾焰
            pygame.draw.rect(image, flame_color2, [
                self.width // 4,  # x坐标
                -4,  # y坐标
                self.width // 2,  # 宽度
                3  # 高度
            ])

    def update(self):
        """更新子弹状态，处理移动和边界检测"""
        # 移动子弹
        self.rect.y += self.speed * self.direction

        # 边界检测：如果子弹移出屏幕，则标记为不活动并销毁
        if self.direction == -1:  # 向上移动的子弹
            if self.rect.bottom < 0:
                self.kill()  # 从所有精灵组中移除
        else:  # 向下移动的子弹
            if self.rect.top > SCREEN_HEIGHT:
                self.kill()  # 从所有精灵组中移除

    def is_player_bullet(self):
        """
        检查是否为玩家子弹
        返回:
            bool: 如果是玩家子弹返回True，否则返回False
        """
        return self.bullet_type == BULLET_TYPE_PLAYER

    def is_enemy_bullet(self):
        """
        检查是否为敌机子弹
        返回:
            bool: 如果是敌机子弹返回True，否则返回False
        """
        return self.bullet_type == BULLET_TYPE_ENEMY

    def get_damage(self):
        """
        获取子弹伤害值
        返回:
            int: 子弹伤害值
        """
        return self.damage

    def deactivate(self):
        """
        停用子弹（标记为不活动状态）
        """
        self.active = False
        self.kill()

    def reset(self, x, y):
        """
        重置子弹状态
        参数:
            x: 新的X坐标
            y: 新的Y坐标
        """
        # 重置位置
        self.rect.centerx = x
        self.rect.centery = y

        # 重置活动状态
        self.active = True
