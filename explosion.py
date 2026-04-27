#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爆炸特效类
实现游戏中的爆炸动画效果，包括敌机被击中后的爆炸效果
支持多帧动画和不同大小的爆炸
"""

import pygame
from config import *


class Explosion(pygame.sprite.Sprite):
    """爆炸特效类，继承自pygame.sprite.Sprite"""

    def __init__(self, x, y, size="medium"):
        """
        初始化爆炸特效
        参数:
            x: 爆炸中心X坐标
            y: 爆炸中心Y坐标
            size: 爆炸大小（"small", "medium", "large"）
        """
        # 调用父类构造函数
        super().__init__()

        # 保存爆炸位置
        self.center_x = x
        self.center_y = y

        # 保存爆炸大小
        self.size = size

        # 根据大小设置爆炸属性
        self._set_size_properties()

        # 创建爆炸帧图像列表
        self.frames = self._create_explosion_frames()

        # 当前帧索引
        self.current_frame = 0

        # 设置初始图像
        self.image = self.frames[self.current_frame]

        # 获取矩形区域（以中心为基准）
        self.rect = self.image.get_rect()
        self.rect.centerx = self.center_x
        self.rect.centery = self.center_y

        # 动画计时器
        self.frame_timer = 0

        # 动画是否完成标志
        self.animation_complete = False

    def _set_size_properties(self):
        """根据爆炸大小设置属性"""
        if self.size == "small":
            # 小型爆炸（例如子弹击中）
            self.width = 20
            self.height = 20
            self.frame_count = 4
            self.frame_duration = 80  # 每帧持续时间（毫秒）
        elif self.size == "large":
            # 大型爆炸（例如大型敌机被摧毁）
            self.width = 80
            self.height = 80
            self.frame_count = EXPLOSION_FRAMES + 2
            self.frame_duration = EXPLOSION_SPEED + 20
        else:
            # 中型爆炸（默认，普通敌机被摧毁）
            self.width = 50
            self.height = 50
            self.frame_count = EXPLOSION_FRAMES
            self.frame_duration = EXPLOSION_SPEED

    def _create_explosion_frames(self):
        """
        创建爆炸动画的所有帧
        返回:
            list: 包含所有帧图像的列表
        """
        frames = []

        # 创建每一帧
        for i in range(self.frame_count):
            # 创建透明背景的Surface
            frame = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

            # 计算当前帧的进度（0.0 - 1.0）
            progress = i / (self.frame_count - 1) if self.frame_count > 1 else 0.5

            # 绘制当前帧的爆炸效果
            self._draw_explosion_frame(frame, progress)

            # 添加到帧列表
            frames.append(frame)

        return frames

    def _draw_explosion_frame(self, surface, progress):
        """
        绘制单帧爆炸效果
        参数:
            surface: 要绘制的Surface
            progress: 当前帧的进度（0.0 - 1.0）
        """
        # 计算中心坐标
        center_x = self.width // 2
        center_y = self.height // 2

        # 根据进度计算爆炸大小（从0到最大，然后稍微收缩）
        if progress < 0.7:
            # 前70%的时间：爆炸扩大
            size_factor = progress / 0.7
        else:
            # 后30%的时间：爆炸稍微收缩并淡出
            size_factor = 1.0 - ((progress - 0.7) / 0.3) * 0.3

        # 计算当前半径
        max_radius = min(self.width, self.height) // 2 - 2
        current_radius = int(max_radius * size_factor)

        # 计算透明度（逐渐消失）
        alpha = int(255 * (1.0 - progress))

        # 绘制多层爆炸效果（模拟火焰和烟雾）

        # 1. 外层火焰（橙色/红色）
        if current_radius > 0:
            flame_color = self._get_gradient_color(
                (255, 100, 0),  # 开始颜色（亮橙色）
                (200, 50, 0),    # 结束颜色（深红色）
                progress
            )
            flame_color_with_alpha = (*flame_color, alpha)

            pygame.draw.circle(
                surface,
                flame_color_with_alpha,
                (center_x, center_y),
                current_radius
            )

        # 2. 中层火焰（黄色/橙色）
        if current_radius > 3:
            inner_radius = int(current_radius * 0.7)
            inner_color = self._get_gradient_color(
                (255, 200, 50),   # 开始颜色（亮黄色）
                (255, 150, 0),    # 结束颜色（橙色）
                progress
            )
            inner_color_with_alpha = (*inner_color, alpha)

            pygame.draw.circle(
                surface,
                inner_color_with_alpha,
                (center_x, center_y),
                inner_radius
            )

        # 3. 核心火焰（白色/亮黄色）
        if current_radius > 6 and progress < 0.5:
            # 核心只在前50%的时间显示
            core_radius = int(current_radius * 0.4)
            core_alpha = int(alpha * (1.0 - progress * 2))  # 更快消失
            core_color = (255, 255, 200, core_alpha)

            pygame.draw.circle(
                surface,
                core_color,
                (center_x, center_y),
                core_radius
            )

        # 4. 添加一些火花效果（随机位置的亮点）
        if progress < 0.6:
            # 只在前60%的时间显示火花
            spark_count = int(5 * (1.0 - progress))
            spark_alpha = int(alpha * 0.8)

            for _ in range(spark_count):
                # 随机火花位置（在爆炸范围内）
                import random
                angle = random.random() * 3.14159 * 2
                distance = random.random() * current_radius * 0.8

                spark_x = center_x + int(distance * 2.5)
                spark_y = center_y + int(distance * 2.5)

                # 火花颜色（亮白色/黄色）
                spark_color = (
                    255,
                    200 + int(55 * (1.0 - progress)),
                    100 + int(100 * (1.0 - progress)),
                    spark_alpha
                )

                # 绘制小火花
                spark_size = int(2 + (1.0 - progress) * 2)
                pygame.draw.circle(
                    surface,
                    spark_color,
                    (spark_x, spark_y),
                    spark_size
                )

    def _get_gradient_color(self, start_color, end_color, progress):
        """
        计算渐变颜色
        参数:
            start_color: 开始颜色（RGB元组）
            end_color: 结束颜色（RGB元组）
            progress: 进度（0.0 - 1.0）
        返回:
            tuple: 计算后的RGB颜色元组
        """
        r = int(start_color[0] + (end_color[0] - start_color[0]) * progress)
        g = int(start_color[1] + (end_color[1] - start_color[1]) * progress)
        b = int(start_color[2] + (end_color[2] - start_color[2]) * progress)

        # 确保颜色值在0-255范围内
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))

        return (r, g, b)

    def update(self):
        """更新爆炸动画状态"""
        # 如果动画已经完成，直接返回
        if self.animation_complete:
            return

        # 更新帧计时器
        self.frame_timer += 16  # 假设60FPS，每帧约16毫秒

        # 检查是否需要切换到下一帧
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.current_frame += 1

            # 检查是否播放完所有帧
            if self.current_frame >= len(self.frames):
                self.animation_complete = True
                self.kill()  # 从所有精灵组中移除
            else:
                # 更新当前帧图像
                self.image = self.frames[self.current_frame]
                # 保持中心位置不变
                self.rect = self.image.get_rect()
                self.rect.centerx = self.center_x
                self.rect.centery = self.center_y

    def is_animation_complete(self):
        """
        检查动画是否完成
        返回:
            bool: 如果动画完成返回True，否则返回False
        """
        return self.animation_complete

    def get_current_frame(self):
        """
        获取当前帧索引
        返回:
            int: 当前帧索引
        """
        return self.current_frame

    def get_total_frames(self):
        """
        获取总帧数
        返回:
            int: 总帧数
        """
        return len(self.frames)

    def reset(self, x=None, y=None):
        """
        重置爆炸动画
        参数:
            x: 新的X坐标（可选）
            y: 新的Y坐标（可选）
        """
        # 更新位置
        if x is not None:
            self.center_x = x
        if y is not None:
            self.center_y = y

        # 重置动画状态
        self.current_frame = 0
        self.frame_timer = 0
        self.animation_complete = False

        # 重置图像和矩形
        self.image = self.frames[self.current_frame]
        self.rect = self.image.get_rect()
        self.rect.centerx = self.center_x
        self.rect.centery = self.center_y
