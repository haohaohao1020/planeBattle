#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞机大战游戏配置文件
包含所有游戏常量、颜色定义、速度设置等
"""

# ==================== 游戏基本设置 ====================
# 游戏窗口宽度
SCREEN_WIDTH = 480

# 游戏窗口高度
SCREEN_HEIGHT = 700

# 游戏帧率（每秒帧数）
FPS = 60

# 游戏标题
GAME_TITLE = "飞机大战"

# 最高分保存文件
HIGH_SCORE_FILE = "high_score.txt"


# ==================== 游戏状态定义 ====================
# 游戏状态：菜单
GAME_STATE_MENU = 0

# 游戏状态：游戏中
GAME_STATE_PLAYING = 1

# 游戏状态：暂停
GAME_STATE_PAUSED = 2

# 游戏状态：游戏结束
GAME_STATE_GAME_OVER = 3


# ==================== 颜色定义（RGB格式） ====================
# 白色
WHITE = (255, 255, 255)

# 黑色
BLACK = (0, 0, 0)

# 红色
RED = (255, 0, 0)

# 绿色
GREEN = (0, 255, 0)

# 蓝色
BLUE = (0, 0, 255)

# 黄色
YELLOW = (255, 255, 0)

# 青色
CYAN = (0, 255, 255)

# 品红色
MAGENTA = (255, 0, 255)

# 灰色
GRAY = (128, 128, 128)

# 背景色（深灰色）
BG_COLOR = (30, 30, 30)


# ==================== 玩家飞机设置 ====================
# 玩家飞机默认速度（像素/帧）
PLAYER_SPEED = 5

# 玩家飞机最大生命值（根据需求，战机只能有一条命）
PLAYER_MAX_HEALTH = 1

# 玩家飞机宽度
PLAYER_WIDTH = 50

# 玩家飞机高度
PLAYER_HEIGHT = 60

# 玩家飞机颜色
PLAYER_COLOR = BLUE

# 玩家无敌状态持续时间（毫秒）
INVINCIBLE_DURATION = 3000

# 玩家子弹威力最大值
MAX_BULLET_POWER = 3


# ==================== 敌机设置 ====================
# 敌机类型定义
# 每个类型包含：名称、颜色、宽度、高度、速度倍数、生命值、得分、射击概率
ENEMY_TYPES = [
    {
        "name": "small",
        "color": RED,
        "width": 30,
        "height": 30,
        "speed_multiplier": 1.8,
        "health": 1,
        "points": 100,
        "shoot_probability": 0.001
    },
    {
        "name": "medium",
        "color": GREEN,
        "width": 40,
        "height": 40,
        "speed_multiplier": 1.3,
        "health": 2,
        "points": 200,
        "shoot_probability": 0.002
    },
    {
        "name": "large",
        "color": MAGENTA,
        "width": 60,
        "height": 50,
        "speed_multiplier": 0.9,
        "health": 3,
        "points": 300,
        "shoot_probability": 0.003
    },
    # 新增两种敌机类型
    {
        "name": "fast",
        "color": CYAN,
        "width": 25,
        "height": 35,
        "speed_multiplier": 2.5,
        "health": 1,
        "points": 150,
        "shoot_probability": 0.0005
    },
    {
        "name": "heavy",
        "color": (180, 100, 255),  # 深紫色
        "width": 70,
        "height": 60,
        "speed_multiplier": 0.5,
        "health": 5,
        "points": 500,
        "shoot_probability": 0.005
    }
]

# 敌机生成间隔（毫秒）
ENEMY_SPAWN_INTERVAL = 1500

# 敌机最小生成间隔（毫秒）
ENEMY_SPAWN_MIN_INTERVAL = 500

# 敌机射击概率基础值
ENEMY_SHOOT_PROBABILITY = 0.002


# ==================== 子弹设置 ====================
# 子弹类型：玩家子弹
BULLET_TYPE_PLAYER = 0

# 子弹类型：敌机子弹
BULLET_TYPE_ENEMY = 1

# 玩家子弹速度（像素/帧）
PLAYER_BULLET_SPEED = 10

# 敌机子弹速度（像素/帧）
ENEMY_BULLET_SPEED = 6

# 玩家子弹宽度
PLAYER_BULLET_WIDTH = 6

# 玩家子弹高度
PLAYER_BULLET_HEIGHT = 15

# 敌机子弹宽度
ENEMY_BULLET_WIDTH = 6

# 敌机子弹高度
ENEMY_BULLET_HEIGHT = 15

# 玩家子弹颜色
PLAYER_BULLET_COLOR = YELLOW

# 敌机子弹颜色
ENEMY_BULLET_COLOR = RED


# ==================== 道具设置 ====================
# 道具类型：生命值恢复
POWERUP_TYPE_HEALTH = 0

# 道具类型：子弹威力增强
POWERUP_TYPE_POWER = 1

# 道具类型：无敌护盾
POWERUP_TYPE_SHIELD = 2

# 道具类型列表
POWERUP_TYPES = [POWERUP_TYPE_HEALTH, POWERUP_TYPE_POWER, POWERUP_TYPE_SHIELD]

# 道具颜色映射
POWERUP_COLORS = {
    POWERUP_TYPE_HEALTH: GREEN,    # 补血道具：绿色
    POWERUP_TYPE_POWER: BLUE,       # 威力道具：蓝色
    POWERUP_TYPE_SHIELD: YELLOW     # 护盾道具：黄色
}

# 道具宽度
POWERUP_WIDTH = 25

# 道具高度
POWERUP_HEIGHT = 25

# 道具速度（像素/帧）
POWERUP_SPEED = 3

# 道具生成间隔（毫秒）
POWERUP_SPAWN_INTERVAL = 8000


# ==================== 爆炸特效设置 ====================
# 爆炸帧数量
EXPLOSION_FRAMES = 8

# 爆炸动画速度（每帧显示时间，毫秒）
EXPLOSION_SPEED = 50

# 爆炸颜色
EXPLOSION_COLOR = (255, 150, 0)  # 橙色


# ==================== Boss设置 ====================
# 每消灭多少架敌机后出现Boss
ENEMIES_TO_KILL_FOR_BOSS = 15

# Boss基础属性
BOSS_BASE_WIDTH = 120
BOSS_BASE_HEIGHT = 100

# Boss基础生命值
BOSS_BASE_HEALTH = 50

# Boss基础射击概率（每帧）
BOSS_BASE_SHOOT_PROBABILITY = 0.02

# Boss子弹速度
BOSS_BULLET_SPEED = 5

# Boss移动速度
BOSS_MOVE_SPEED = 2

# Boss生成后的Y位置（不会飞出屏幕）
BOSS_Y_POSITION = 80

# Boss每级增加的属性
# 每消灭一个Boss，下一个Boss更强
BOSS_HEALTH_INCREASE_PER_LEVEL = 30
BOSS_SHOOT_PROBABILITY_INCREASE = 0.008
BOSS_SPEED_INCREASE = 0.3

# Boss得分
BOSS_BASE_POINTS = 2000

# Boss颜色
BOSS_COLOR = (255, 50, 50)  # 深红色
BOSS_HIGHLIGHT_COLOR = (255, 100, 100)  # 亮红色

# Boss血量条设置
BOSS_HEALTH_BAR_WIDTH = 300
BOSS_HEALTH_BAR_HEIGHT = 20
BOSS_HEALTH_BAR_Y = 10  # 血量条在屏幕顶部的Y位置
BOSS_HEALTH_BAR_BG_COLOR = (50, 50, 50)  # 血量条背景色
BOSS_HEALTH_BAR_FG_COLOR = (255, 0, 0)  # 血量条前景色
BOSS_HEALTH_BAR_BORDER_COLOR = WHITE  # 血量条边框色


# ==================== 游戏难度设置 ====================
# 每升级一级需要的分数
LEVEL_UP_SCORE = 1000

# 等级提升后速度增加倍数
SPEED_INCREASE_MULTIPLIER = 0.1

# 等级提升后敌机生成间隔减少量（毫秒）
SPAWN_INTERVAL_DECREASE = 100

# 等级提升后敌机射击概率增加量
SHOOT_PROBABILITY_INCREASE = 0.0005


# ==================== 音频设置 ====================
# 音量设置（0.0 - 1.0）
# 背景音乐音量
BGM_VOLUME = 0.5

# 音效音量
SFX_VOLUME = 0.7

# 音频文件路径（如果有音频文件的话）
# 背景音乐路径
BGM_PATH = "assets/bg_music.mp3"

# 射击音效路径
SHOOT_SFX_PATH = "assets/shoot.wav"

# 击中音效路径
HIT_SFX_PATH = "assets/hit.wav"

# 爆炸音效路径
EXPLOSION_SFX_PATH = "assets/explosion.wav"

# 道具音效路径
POWERUP_SFX_PATH = "assets/powerup.wav"

# 游戏结束音效路径
GAME_OVER_SFX_PATH = "assets/game_over.wav"

# 等级提升音效路径
LEVEL_UP_SFX_PATH = "assets/level_up.wav"
