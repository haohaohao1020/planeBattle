#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
道具类
支持三种类型的道具：补血、增加子弹威力、无敌时间
具有不同的颜色和效果
"""

import pygame
import random
from config import *


class PowerUp(pygame.sprite.Sprite):
    """道具类，继承自pygame.sprite.Sprite"""

    def __init__(self, powerup_type, x=None, y=None):
        """
        初始化道具
        参数:
            powerup_type: 道具类型（POWERUP_TYPE_HEALTH、POWERUP_TYPE_POWER、POWERUP_TYPE_SHIELD）
            x: 道具初始X坐标，如果为None则随机生成
            y: 道具初始Y坐标，如果为None则随机生成
        """
        # 调用父类构造函数
        super().__init__()

        # 保存道具类型
        self.type = powerup_type

        # 设置道具属性
        self.width = POWERUP_WIDTH
        self.height = POWERUP_HEIGHT
        self.speed = POWERUP_SPEED

        # 根据道具类型设置颜色
        self.color = POWERUP_COLORS.get(powerup_type, WHITE)

        # 创建道具图像
        self.image = self._create_powerup_image()

        # 获取道具矩形区域
        self.rect = self.image.get_rect()

        # 设置初始位置
        if x is None:
            # 随机X位置
            self.rect.x = random.randint(0, SCREEN_WIDTH - self.width)
        else:
            self.rect.x = x

        if y is None:
            # 默认在屏幕上方
            self.rect.y = -self.height
        else:
            self.rect.y = y

        # 动画相关属性
        self.animation_timer = 0
        self.animation_speed = 100  # 动画速度（毫秒）
        self.animation_frame = 0

        # 旋转角度（用于动画效果）
        self.rotation_angle = 0
        self.rotation_speed = 2  # 每帧旋转角度

    def _create_powerup_image(self):
        """
        创建道具图像
        返回：pygame.Surface对象
        """
        # 创建一个透明背景的Surface
        image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # 根据道具类型绘制不同形状和图标
        if self.type == POWERUP_TYPE_HEALTH:
            # 补血道具：绿色，带有十字标志
            self._draw_health_powerup(image)
        elif self.type == POWERUP_TYPE_POWER:
            # 威力道具：蓝色，带有闪电/星星标志
            self._draw_power_powerup(image)
        elif self.type == POWERUP_TYPE_SHIELD:
            # 护盾道具：黄色，带有盾牌/保护标志
            self._draw_shield_powerup(image)
        else:
            # 默认形状
            self._draw_default_powerup(image)

        return image

    def _draw_health_powerup(self, image):
        """绘制补血道具（绿色，十字标志）"""
        # 主体：圆形背景
        pygame.draw.ellipse(image, self.color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 绘制白色十字（加号）
        cross_color = WHITE
        cross_width = self.width // 4
        cross_height = self.height // 4

        # 垂直部分
        pygame.draw.rect(image, cross_color, [
            (self.width - cross_width) // 2,  # x坐标
            (self.height - self.height // 2) // 2,  # y坐标
            cross_width,  # 宽度
            self.height // 2  # 高度
        ])

        # 水平部分
        pygame.draw.rect(image, cross_color, [
            (self.width - self.width // 2) // 2,  # x坐标
            (self.height - cross_height) // 2,  # y坐标
            self.width // 2,  # 宽度
            cross_height  # 高度
        ])

        # 添加光晕效果
        glow_color = tuple(min(c + 40, 255) for c in self.color)
        pygame.draw.ellipse(image, glow_color, [
            self.width // 6,  # x坐标
            self.height // 6,  # y坐标
            self.width * 2 // 3,  # 宽度
            self.height * 2 // 3  # 高度
        ], 2)  # 2像素宽的边框

    def _draw_power_powerup(self, image):
        """绘制威力道具（蓝色，闪电/星星标志）"""
        # 主体：圆角矩形
        pygame.draw.ellipse(image, self.color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 绘制白色星星/闪电标志（简化为三角形组合）
        star_color = WHITE

        # 绘制向上的箭头/闪电形状
        pygame.draw.polygon(image, star_color, [
            (self.width // 2, 2),  # 顶部
            (self.width * 3 // 4, self.height // 3),  # 右中
            (self.width // 2, self.height * 2 // 3),  # 底部
            (self.width // 4, self.height // 3)  # 左中
        ])

        # 添加光晕效果
        glow_color = tuple(min(c + 40, 255) for c in self.color)
        pygame.draw.ellipse(image, glow_color, [
            self.width // 6,  # x坐标
            self.height // 6,  # y坐标
            self.width * 2 // 3,  # 宽度
            self.height * 2 // 3  # 高度
        ], 2)  # 2像素宽的边框

    def _draw_shield_powerup(self, image):
        """绘制护盾道具（黄色，盾牌标志）"""
        # 主体：盾牌形状
        pygame.draw.ellipse(image, self.color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 绘制白色盾牌/保护标志
        shield_color = WHITE

        # 绘制简化的盾牌形状
        pygame.draw.polygon(image, shield_color, [
            (self.width // 2, 3),  # 顶部
            (self.width - 3, self.height // 3),  # 右上角
            (self.width - 3, self.height * 2 // 3),  # 右下角
            (self.width // 2, self.height - 3),  # 底部
            (3, self.height * 2 // 3),  # 左下角
            (3, self.height // 3)  # 左上角
        ], 2)  # 2像素宽的边框

        # 绘制中心圆点
        pygame.draw.ellipse(image, shield_color, [
            self.width // 3,  # x坐标
            self.height // 3,  # y坐标
            self.width // 3,  # 宽度
            self.height // 3  # 高度
        ])

        # 添加光晕效果
        glow_color = tuple(min(c + 40, 255) for c in self.color)
        pygame.draw.ellipse(image, glow_color, [
            self.width // 6,  # x坐标
            self.height // 6,  # y坐标
            self.width * 2 // 3,  # 宽度
            self.height * 2 // 3  # 高度
        ], 2)  # 2像素宽的边框

    def _draw_default_powerup(self, image):
        """绘制默认道具形状"""
        # 简单的圆形
        pygame.draw.ellipse(image, self.color, [
            0,  # x坐标
            0,  # y坐标
            self.width,  # 宽度
            self.height  # 高度
        ])

        # 添加光晕效果
        glow_color = tuple(min(c + 40, 255) for c in self.color)
        pygame.draw.ellipse(image, glow_color, [
            self.width // 6,  # x坐标
            self.height // 6,  # y坐标
            self.width * 2 // 3,  # 宽度
            self.height * 2 // 3  # 高度
        ], 2)  # 2像素宽的边框

    def update(self):
        """更新道具状态，处理移动和动画"""
        # 移动道具（向下）
        self.rect.y += self.speed

        # 更新动画
        self._update_animation()

        # 边界检测：如果道具移出屏幕底部，则销毁
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()  # 从所有精灵组中移除

    def _update_animation(self):
        """更新道具动画效果"""
        # 简单的旋转动画（通过更新绘制时的角度来实现）
        self.rotation_angle += self.rotation_speed

        # 限制角度在0-360度范围内
        if self.rotation_angle >= 360:
            self.rotation_angle -= 360

    def is_health_powerup(self):
        """
        检查是否为补血道具
        返回:
            bool: 如果是补血道具返回True，否则返回False
        """
        return self.type == POWERUP_TYPE_HEALTH

    def is_power_powerup(self):
        """
        检查是否为威力道具
        返回:
            bool: 如果是威力道具返回True，否则返回False
        """
        return self.type == POWERUP_TYPE_POWER

    def is_shield_powerup(self):
        """
        检查是否为护盾道具
        返回:
            bool: 如果是护盾道具返回True，否则返回False
        """
        return self.type == POWERUP_TYPE_SHIELD

    def get_type_name(self):
        """
        获取道具类型名称
        返回:
            str: 道具类型名称
        """
        type_names = {
            POWERUP_TYPE_HEALTH: "生命值恢复",
            POWERUP_TYPE_POWER: "子弹威力增强",
            POWERUP_TYPE_SHIELD: "无敌护盾"
        }
        return type_names.get(self.type, "未知道具")

    def apply_effect(self, player, game_state):
        """
        应用道具效果
        参数:
            player: 玩家飞机对象
            game_state: 游戏状态对象（可以包含游戏的当前状态信息）
        返回:
            str: 应用效果的描述信息
        """
        if self.type == POWERUP_TYPE_HEALTH:
            # 补血效果：增加玩家生命值
            if player.health < player.max_health:
                player.health += 1
                if player.health > player.max_health:
                    player.health = player.max_health
                return f"获得生命值恢复！当前生命值：{player.health}/{player.max_health}"
            else:
                return "生命值已满，无需恢复！"

        elif self.type == POWERUP_TYPE_POWER:
            # 威力效果：增加子弹威力
            # 这里需要修改游戏主逻辑中的子弹威力值
            # 返回一个标识，让主逻辑处理
            return "POWER_INCREASE"

        elif self.type == POWERUP_TYPE_SHIELD:
            # 护盾效果：无敌时间
            # 这里需要修改游戏主逻辑中的无敌状态
            # 返回一个标识，让主逻辑处理
            return "SHIELD_ACTIVATE"

        return "应用了未知道具效果"

    def deactivate(self):
        """
        停用道具（标记为不活动状态）
        """
        self.kill()
