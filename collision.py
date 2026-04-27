#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
碰撞检测系统
处理游戏中所有对象之间的碰撞检测和响应
包括玩家子弹击敌机、敌机子弹击玩家、敌机撞玩家、玩家拾取道具等
"""

import pygame
from config import *


class CollisionManager:
    """碰撞管理器类，负责处理游戏中的所有碰撞检测"""

    def __init__(self):
        """初始化碰撞管理器"""
        # 碰撞计数器（用于统计和调试）
        self.collision_count = 0

        # 碰撞事件列表（用于记录碰撞事件）
        self.collision_events = []

    def check_all_collisions(self, player, player_bullets, enemy_bullets, enemies, powerups):
        """
        检测所有碰撞
        参数:
            player: 玩家飞机对象
            player_bullets: 玩家子弹精灵组
            enemy_bullets: 敌机子弹精灵组
            enemies: 敌机精灵组
            powerups: 道具精灵组
        返回:
            dict: 包含所有碰撞结果的字典
        """
        # 初始化碰撞结果
        collision_results = {
            "player_bullet_hit_enemy": [],  # 玩家子弹击中敌机
            "enemy_bullet_hit_player": False,  # 敌机子弹击中玩家
            "enemy_hit_player": [],  # 敌机撞击玩家
            "player_got_powerup": [],  # 玩家拾取道具
            "player_died": False  # 玩家是否死亡
        }

        try:
            # 1. 检测玩家子弹击中敌机
            if player_bullets and enemies:
                collision_results["player_bullet_hit_enemy"] = self._check_player_bullet_enemy_collision(
                    player_bullets, enemies
                )

            # 2. 检测敌机子弹击中玩家
            if player and enemy_bullets:
                collision_results["enemy_bullet_hit_player"] = self._check_enemy_bullet_player_collision(
                    player, enemy_bullets
                )

            # 3. 检测敌机撞击玩家
            if player and enemies:
                collision_results["enemy_hit_player"] = self._check_enemy_player_collision(
                    player, enemies
                )

            # 4. 检测玩家拾取道具
            if player and powerups:
                collision_results["player_got_powerup"] = self._check_player_powerup_collision(
                    player, powerups
                )

            # 检查玩家是否死亡
            if player and player.health <= 0:
                collision_results["player_died"] = True

            # 更新碰撞计数器
            if any(collision_results.values()):
                self.collision_count += 1

        except Exception as e:
            print(f"碰撞检测错误: {e}")
            import traceback
            traceback.print_exc()

        return collision_results

    def _check_player_bullet_enemy_collision(self, player_bullets, enemies):
        """
        检测玩家子弹击中敌机
        参数:
            player_bullets: 玩家子弹精灵组
            enemies: 敌机精灵组
        返回:
            list: 击中的敌机列表，每个元素包含敌机对象和击中的子弹对象
        """
        hit_enemies = []

        # 遍历每个玩家子弹
        for bullet in player_bullets:
            # 检测子弹是否击中敌机
            collided_enemies = pygame.sprite.spritecollide(
                bullet, enemies, False, pygame.sprite.collide_rect
            )

            # 处理每个击中的敌机
            for enemy in collided_enemies:
                # 记录碰撞事件
                self._record_collision_event("player_bullet_hit_enemy", bullet, enemy)

                # 添加到击中列表
                hit_enemies.append({
                    "enemy": enemy,
                    "bullet": bullet,
                    "damage": bullet.get_damage()
                })

                # 销毁子弹
                bullet.kill()

        return hit_enemies

    def _check_enemy_bullet_player_collision(self, player, enemy_bullets):
        """
        检测敌机子弹击中玩家
        参数:
            player: 玩家飞机对象
            enemy_bullets: 敌机子弹精灵组
        返回:
            bool: 是否击中玩家
        """
        # 检测玩家是否被子弹击中
        collided_bullets = pygame.sprite.spritecollide(
            player, enemy_bullets, True, pygame.sprite.collide_rect
        )

        if collided_bullets:
            # 记录碰撞事件
            for bullet in collided_bullets:
                self._record_collision_event("enemy_bullet_hit_player", bullet, player)

            return True

        return False

    def _check_enemy_player_collision(self, player, enemies):
        """
        检测敌机撞击玩家
        参数:
            player: 玩家飞机对象
            enemies: 敌机精灵组
        返回:
            list: 撞击玩家的敌机列表
        """
        hit_enemies = []

        # 检测敌机是否撞击玩家
        collided_enemies = pygame.sprite.spritecollide(
            player, enemies, False, pygame.sprite.collide_rect
        )

        # 处理每个撞击的敌机
        for enemy in collided_enemies:
            # 记录碰撞事件
            self._record_collision_event("enemy_hit_player", enemy, player)

            # 添加到撞击列表
            hit_enemies.append(enemy)

        return hit_enemies

    def _check_player_powerup_collision(self, player, powerups):
        """
        检测玩家拾取道具
        参数:
            player: 玩家飞机对象
            powerups: 道具精灵组
        返回:
            list: 拾取的道具列表
        """
        got_powerups = []

        # 检测玩家是否拾取道具
        collided_powerups = pygame.sprite.spritecollide(
            player, powerups, True, pygame.sprite.collide_rect
        )

        # 处理每个拾取的道具
        for powerup in collided_powerups:
            # 记录碰撞事件
            self._record_collision_event("player_got_powerup", player, powerup)

            # 添加到拾取列表
            got_powerups.append(powerup)

        return got_powerups

    def _record_collision_event(self, event_type, obj1, obj2):
        """
        记录碰撞事件（用于调试和统计）
        参数:
            event_type: 事件类型
            obj1: 第一个对象
            obj2: 第二个对象
        """
        event = {
            "type": event_type,
            "obj1_type": type(obj1).__name__,
            "obj2_type": type(obj2).__name__,
            "timestamp": pygame.time.get_ticks()
        }

        self.collision_events.append(event)

        # 限制事件列表长度，避免内存溢出
        if len(self.collision_events) > 1000:
            self.collision_events = self.collision_events[-500:]

    def check_collision_between_groups(self, group1, group2, kill1=False, kill2=False):
        """
        检测两个精灵组之间的碰撞
        参数:
            group1: 第一个精灵组
            group2: 第二个精灵组
            kill1: 是否销毁第一个精灵组中碰撞的精灵
            kill2: 是否销毁第二个精灵组中碰撞的精灵
        返回:
            dict: 碰撞结果字典，键是group1中的精灵，值是group2中与之碰撞的精灵列表
        """
        try:
            # 使用pygame的groupcollide函数检测两个精灵组之间的碰撞
            collisions = pygame.sprite.groupcollide(
                group1, group2, kill1, kill2, pygame.sprite.collide_rect
            )

            # 记录碰撞事件
            for sprite1, sprite2_list in collisions.items():
                for sprite2 in sprite2_list:
                    self._record_collision_event("group_collision", sprite1, sprite2)

            return collisions

        except Exception as e:
            print(f"组碰撞检测错误: {e}")
            return {}

    def check_collision_between_sprite_and_group(self, sprite, group, kill_sprite=False, kill_group=False):
        """
        检测单个精灵与精灵组之间的碰撞
        参数:
            sprite: 单个精灵
            group: 精灵组
            kill_sprite: 是否销毁单个精灵
            kill_group: 是否销毁精灵组中碰撞的精灵
        返回:
            list: 与之碰撞的精灵列表
        """
        try:
            # 使用pygame的spritecollide函数检测单个精灵与精灵组之间的碰撞
            collided_sprites = pygame.sprite.spritecollide(
                sprite, group, kill_group, pygame.sprite.collide_rect
            )

            # 记录碰撞事件
            for collided_sprite in collided_sprites:
                self._record_collision_event("sprite_group_collision", sprite, collided_sprite)

            # 如果需要销毁单个精灵且有碰撞，则销毁
            if kill_sprite and collided_sprites:
                sprite.kill()

            return collided_sprites

        except Exception as e:
            print(f"精灵与组碰撞检测错误: {e}")
            return []

    def check_collision_between_sprites(self, sprite1, sprite2):
        """
        检测两个单个精灵之间的碰撞
        参数:
            sprite1: 第一个精灵
            sprite2: 第二个精灵
        返回:
            bool: 是否碰撞
        """
        try:
            # 使用pygame的collide_rect函数检测两个矩形之间的碰撞
            collision = pygame.sprite.collide_rect(sprite1, sprite2)

            # 记录碰撞事件
            if collision:
                self._record_collision_event("sprite_sprite_collision", sprite1, sprite2)

            return collision

        except Exception as e:
            print(f"精灵与精灵碰撞检测错误: {e}")
            return False

    def get_collision_count(self):
        """
        获取碰撞计数器值
        返回:
            int: 碰撞计数器值
        """
        return self.collision_count

    def reset_collision_count(self):
        """
        重置碰撞计数器
        """
        self.collision_count = 0

    def get_recent_collisions(self, count=10):
        """
        获取最近的碰撞事件
        参数:
            count: 获取的事件数量
        返回:
            list: 最近的碰撞事件列表
        """
        return self.collision_events[-count:] if self.collision_events else []

    def clear_collision_events(self):
        """
        清除所有碰撞事件记录
        """
        self.collision_events = []

    def check_pixel_perfect_collision(self, sprite1, sprite2):
        """
        检测两个精灵之间的像素级精确碰撞（更精确但更慢）
        参数:
            sprite1: 第一个精灵
            sprite2: 第二个精灵
        返回:
            bool: 是否碰撞
        """
        try:
            # 使用pygame的collide_mask函数进行像素级精确碰撞检测
            # 注意：需要精灵有mask属性
            if hasattr(sprite1, 'mask') and hasattr(sprite2, 'mask'):
                collision = pygame.sprite.collide_mask(sprite1, sprite2)
            else:
                # 如果没有mask，使用矩形碰撞
                collision = pygame.sprite.collide_rect(sprite1, sprite2)

            # 记录碰撞事件
            if collision:
                self._record_collision_event("pixel_perfect_collision", sprite1, sprite2)

            return collision

        except Exception as e:
            print(f"像素级碰撞检测错误: {e}")
            # 出错时使用矩形碰撞作为后备
            return self.check_collision_between_sprites(sprite1, sprite2)

    def create_collision_mask(self, sprite):
        """
        为精灵创建碰撞mask（用于像素级精确碰撞检测）
        参数:
            sprite: 要创建mask的精灵
        """
        try:
            # 使用pygame的mask.from_surface函数从图像创建mask
            sprite.mask = pygame.mask.from_surface(sprite.image)
        except Exception as e:
            print(f"创建碰撞mask错误: {e}")
