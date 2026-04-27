#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频管理器类
处理游戏中的音效和背景音乐
支持背景音乐播放、各种音效播放（射击、击中、爆炸等）
设计时考虑了音频文件可能缺失的情况，能够优雅处理
"""

import pygame
import os
from config import *


class AudioManager:
    """音频管理器类"""

    def __init__(self):
        """初始化音频管理器"""
        # 初始化pygame混音器
        try:
            pygame.mixer.init()
            self.initialized = True
        except Exception as e:
            print(f"音频初始化失败: {e}")
            print("游戏将继续运行，但没有声音效果")
            self.initialized = False
            return

        # 音量设置
        self.bgm_volume = BGM_VOLUME
        self.sfx_volume = SFX_VOLUME

        # 音频对象字典
        self.sounds = {}
        self.bgm = None

        # 播放状态
        self.bgm_playing = False
        self.sfx_enabled = True

        # 尝试加载音频文件
        self._load_audio_files()

    def _load_audio_files(self):
        """
        尝试加载所有音频文件
        如果文件不存在或加载失败，不会抛出异常，只是记录下来
        """
        if not self.initialized:
            return

        print("正在加载音频文件...")

        # 尝试加载背景音乐
        try:
            if os.path.exists(BGM_PATH):
                self.bgm = pygame.mixer.Sound(BGM_PATH)
                self.bgm.set_volume(self.bgm_volume)
                print(f"✓ 背景音乐加载成功: {BGM_PATH}")
            else:
                print(f"✗ 背景音乐文件不存在: {BGM_PATH}")
                print("  提示: 可以将音乐文件放在 assets/ 目录下，命名为 bg_music.mp3")
        except Exception as e:
            print(f"✗ 背景音乐加载失败: {e}")
            self.bgm = None

        # 尝试加载射击音效
        try:
            if os.path.exists(SHOOT_SFX_PATH):
                self.sounds['shoot'] = pygame.mixer.Sound(SHOOT_SFX_PATH)
                self.sounds['shoot'].set_volume(self.sfx_volume)
                print(f"✓ 射击音效加载成功: {SHOOT_SFX_PATH}")
            else:
                print(f"  射击音效文件不存在: {SHOOT_SFX_PATH}")
        except Exception as e:
            print(f"  射击音效加载失败: {e}")

        # 尝试加载击中音效
        try:
            if os.path.exists(HIT_SFX_PATH):
                self.sounds['hit'] = pygame.mixer.Sound(HIT_SFX_PATH)
                self.sounds['hit'].set_volume(self.sfx_volume)
                print(f"✓ 击中音效加载成功: {HIT_SFX_PATH}")
            else:
                print(f"  击中音效文件不存在: {HIT_SFX_PATH}")
        except Exception as e:
            print(f"  击中音效加载失败: {e}")

        # 尝试加载爆炸音效
        try:
            if os.path.exists(EXPLOSION_SFX_PATH):
                self.sounds['explosion'] = pygame.mixer.Sound(EXPLOSION_SFX_PATH)
                self.sounds['explosion'].set_volume(self.sfx_volume)
                print(f"✓ 爆炸音效加载成功: {EXPLOSION_SFX_PATH}")
            else:
                print(f"  爆炸音效文件不存在: {EXPLOSION_SFX_PATH}")
        except Exception as e:
            print(f"  爆炸音效加载失败: {e}")

        # 尝试加载道具音效
        try:
            if os.path.exists(POWERUP_SFX_PATH):
                self.sounds['powerup'] = pygame.mixer.Sound(POWERUP_SFX_PATH)
                self.sounds['powerup'].set_volume(self.sfx_volume)
                print(f"✓ 道具音效加载成功: {POWERUP_SFX_PATH}")
            else:
                print(f"  道具音效文件不存在: {POWERUP_SFX_PATH}")
        except Exception as e:
            print(f"  道具音效加载失败: {e}")

        # 尝试加载游戏结束音效
        try:
            if os.path.exists(GAME_OVER_SFX_PATH):
                self.sounds['game_over'] = pygame.mixer.Sound(GAME_OVER_SFX_PATH)
                self.sounds['game_over'].set_volume(self.sfx_volume)
                print(f"✓ 游戏结束音效加载成功: {GAME_OVER_SFX_PATH}")
            else:
                print(f"  游戏结束音效文件不存在: {GAME_OVER_SFX_PATH}")
        except Exception as e:
            print(f"  游戏结束音效加载失败: {e}")

        # 尝试加载等级提升音效
        try:
            if os.path.exists(LEVEL_UP_SFX_PATH):
                self.sounds['level_up'] = pygame.mixer.Sound(LEVEL_UP_SFX_PATH)
                self.sounds['level_up'].set_volume(self.sfx_volume)
                print(f"✓ 等级提升音效加载成功: {LEVEL_UP_SFX_PATH}")
            else:
                print(f"  等级提升音效文件不存在: {LEVEL_UP_SFX_PATH}")
        except Exception as e:
            print(f"  等级提升音效加载失败: {e}")

        print("音频加载完成！")
        if not self.sounds and not self.bgm:
            print("注意: 没有加载任何音频文件，游戏将运行在静音模式")
            print("      如需添加音效，请在 assets/ 目录下放置相应的音频文件")

    def play_background(self, loops=-1):
        """
        播放背景音乐
        参数:
            loops: 循环次数，-1表示无限循环
        """
        if not self.initialized or not self.bgm:
            return

        try:
            # 停止当前播放的背景音乐
            self.stop_background()

            # 播放新的背景音乐
            self.bgm.play(loops)
            self.bgm_playing = True
        except Exception as e:
            print(f"播放背景音乐失败: {e}")

    def stop_background(self):
        """停止背景音乐"""
        if not self.initialized:
            return

        try:
            if self.bgm and self.bgm_playing:
                self.bgm.stop()
                self.bgm_playing = False
        except Exception as e:
            print(f"停止背景音乐失败: {e}")

    def pause_background(self):
        """暂停背景音乐"""
        if not self.initialized:
            return

        try:
            if self.bgm and self.bgm_playing:
                pygame.mixer.pause()
        except Exception as e:
            print(f"暂停背景音乐失败: {e}")

    def resume_background(self):
        """恢复背景音乐"""
        if not self.initialized:
            return

        try:
            if self.bgm and self.bgm_playing:
                pygame.mixer.unpause()
        except Exception as e:
            print(f"恢复背景音乐失败: {e}")

    def play_sound(self, sound_name):
        """
        播放指定音效
        参数:
            sound_name: 音效名称（'shoot', 'hit', 'explosion', 'powerup', 'game_over', 'level_up'）
        """
        if not self.initialized or not self.sfx_enabled:
            return

        try:
            if sound_name in self.sounds:
                self.sounds[sound_name].play()
        except Exception as e:
            print(f"播放音效 '{sound_name}' 失败: {e}")

    def play_shoot(self):
        """播放射击音效"""
        self.play_sound('shoot')

    def play_hit(self):
        """播放击中音效"""
        self.play_sound('hit')

    def play_explosion(self):
        """播放爆炸音效"""
        self.play_sound('explosion')

    def play_powerup(self):
        """播放道具音效"""
        self.play_sound('powerup')

    def play_game_over(self):
        """播放游戏结束音效"""
        self.play_sound('game_over')

    def play_level_up(self):
        """播放等级提升音效"""
        self.play_sound('level_up')

    def set_bgm_volume(self, volume):
        """
        设置背景音乐音量
        参数:
            volume: 音量值（0.0 - 1.0）
        """
        if not self.initialized:
            return

        try:
            self.bgm_volume = max(0.0, min(1.0, volume))
            if self.bgm:
                self.bgm.set_volume(self.bgm_volume)
        except Exception as e:
            print(f"设置背景音乐音量失败: {e}")

    def set_sfx_volume(self, volume):
        """
        设置音效音量
        参数:
            volume: 音量值（0.0 - 1.0）
        """
        if not self.initialized:
            return

        try:
            self.sfx_volume = max(0.0, min(1.0, volume))
            for sound in self.sounds.values():
                sound.set_volume(self.sfx_volume)
        except Exception as e:
            print(f"设置音效音量失败: {e}")

    def get_bgm_volume(self):
        """
        获取背景音乐音量
        返回:
            float: 音量值（0.0 - 1.0）
        """
        return self.bgm_volume

    def get_sfx_volume(self):
        """
        获取音效音量
        返回:
            float: 音量值（0.0 - 1.0）
        """
        return self.sfx_volume

    def toggle_sfx(self):
        """切换音效开关状态"""
        self.sfx_enabled = not self.sfx_enabled
        return self.sfx_enabled

    def is_sfx_enabled(self):
        """
        检查音效是否启用
        返回:
            bool: 如果音效启用返回True，否则返回False
        """
        return self.sfx_enabled

    def is_bgm_playing(self):
        """
        检查背景音乐是否正在播放
        返回:
            bool: 如果正在播放返回True，否则返回False
        """
        return self.bgm_playing

    def stop_all(self):
        """停止所有音频播放"""
        if not self.initialized:
            return

        try:
            # 停止背景音乐
            self.stop_background()

            # 停止所有音效
            for sound in self.sounds.values():
                sound.stop()

            # 停止所有混音器通道
            pygame.mixer.stop()
        except Exception as e:
            print(f"停止所有音频失败: {e}")

    def is_initialized(self):
        """
        检查音频管理器是否初始化成功
        返回:
            bool: 如果初始化成功返回True，否则返回False
        """
        return self.initialized

    def get_available_sounds(self):
        """
        获取可用的音效列表
        返回:
            list: 可用音效名称列表
        """
        return list(self.sounds.keys())

    def has_bgm(self):
        """
        检查是否有背景音乐
        返回:
            bool: 如果有背景音乐返回True，否则返回False
        """
        return self.bgm is not None
