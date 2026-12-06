# -*- coding: utf-8 -*-
"""Cấu hình toàn cục cho game Nghê Vương - Hắc Ám."""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")
LEADERBOARD_FILE = os.path.join(DATA_DIR, "leaderboard.json")
INTRO_VIDEO_FILE = os.path.join(ASSETS_DIR, "intro.mp4")

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
)
MODEL_FILE = os.path.join(BASE_DIR, "pose_landmarker_lite.task")

# Màn hình & FPS
W, H = 1280, 720
FPS = 60
PREVIEW_W, PREVIEW_H = 280, 210

# Chỉ số chiến đấu
BOSS_MAX_HP = 5000
PHASE_2_THRESHOLD = 2500
STUN_DURATION = 4.0
MAX_HEAL_PHASE_2 = 1000
HEAL_REDUCE_PER_HIT = 50
PLAYER_MAX_HP = 450
ENERGY_MAX = 100

PUNCH_DAMAGE = 45
PUNCH_COOLDOWN = 0.22         # Nhịp hồi chiêu đánh thường
PUNCH_ENERGY = 8
HEAVY_DAMAGE = 110
ULTI_DAMAGE = 450
ULTI_STUN = 3.0
STUN_BONUS = 1.5              # Đánh boss đang choáng +50% sát thương
FIRE_DAMAGE = 18
SLAM_DAMAGE = 14
BLOCK_REDUCE = 0.70           # Thủ giảm 70% sát thương
DODGE_ENERGY = 15             # Né thành công cộng năng lượng
FIRE_TELEGRAPH = 1.4
SLAM_TELEGRAPH = 1.7
GRACE = 0.22                  # Ân hạn độ trễ camera

# Vị trí trên sân đấu
PLAYER_X, PLAYER_Y = 640, 640
BOSS_BLIT = (260, 70)
MOVE_PIXELS_PER_SW = 340      # Dịch 1 bề rộng vai = 340 px
MAX_MOVE = 400                # Giới hạn dịch chuyển +-400 px
FIRE_ZONE_R = 140             # Bán kính vòng lửa

# ======================================================================
# NGƯỠNG NHẬN DIỆN TƯ THẾ (MediaPipe Pose)
# ======================================================================
# 1. Tracking chân & trạng thái di chuyển
MOVE_HISTORY_SEC = 0.22       # Cửa sổ thời gian tính vận tốc chân/thân (giây)
LEG_SPEED_THR = 0.50          # Tốc độ ngang trung điểm chân (đơn vị: sw / giây) để tính là đang di chuyển
FOOT_STEP_SPEED_THR = 0.75    # Tốc độ di chuyển của từng cổ chân (nhấc/bước chân)
BODY_SPEED_THR = 0.55         # Tốc độ ngang thân (dự phòng khi chân khuất)
STEP_LIFT_DELTA_THR = 0.14    # Chênh lệch độ cao 2 cổ chân thay đổi đột ngột khi bước
MOVE_STOP_HOLD = 0.18         # Giữ trạng thái "đang di chuyển" thêm 0.18s để HUD / tracking ổn định
MOVE_INPUT_DEADZONE = 0.035    # Bỏ rung vị trí rất nhỏ quanh tâm đứng
MOVE_INPUT_SMOOTH_TAU = 0.075 # Hằng số làm mượt vị trí ngang (giây)

# 2. Đánh thường (độc lập với tracking chân)
HAND_UP_PUNCH_Y = -0.05  # Tay "giơ lên" chỉ cần cao hơn đường vai một chút
HAND_DOWN_PUNCH_Y = 0.14 # Hạ tay qua dưới vai một chút là kích hoạt ngay
PUNCH_DOWN_VEL_THR = 1.35     # Hoặc vung tay đi xuống nhanh (sw / giây) cũng kích hoạt ngay
PUNCH_MIN_DUR = 0.03
PUNCH_MAX_DUR = 4.0
PUNCH_TRACKER_CD = 0.16

# 3. Đòn Thủ: Đặt chéo tay trước ngực (hình chữ X trước ngực)
BLOCK_CHEST_Y_MIN = -0.10     # Cổ tay ngang vùng vai trên / dưới cằm...
BLOCK_CHEST_Y_MAX = 0.65      # ...đến ngang ngực dưới / trên rốn
BLOCK_HOLD = 0.12             # Giữ thế chéo tay trước ngực 0.12s để kích hoạt
BLOCK_RELEASE = 0.15          # Trễ nhả thủ 0.15s chống nhiễu camera

# 4. Ulti
ULTI_ABOVE_NOSE = 0.35        # Cả hai cổ tay cao hơn mũi 0.35 sw
ULTI_HOLD = 0.40

# Khung xương vẽ lên preview camera (gồm cả phần thân trên & chân)
SKELETON_UPPER = [
    (0, 11), (0, 12),
    (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24),
]
SKELETON_LEGS = [
    (23, 25), (25, 27), (27, 29), (27, 31),
    (24, 26), (26, 28), (28, 30), (28, 32),
]

# Bảng màu giao diện (dễ chỉnh sửa lại theo Figma sau này)
COLORS = {
    "bg_dark": (14, 11, 26),
    "panel": (26, 20, 44),
    "panel_light": (38, 30, 62),
    "border": (110, 96, 150),
    "gold": (255, 212, 86),
    "gold_dark": (190, 142, 42),
    "cyan": (110, 236, 255),
    "green": (90, 235, 145),
    "red": (245, 86, 86),
    "orange": (255, 154, 66),
    "text": (240, 238, 248),
    "muted": (165, 158, 190),
    "locked": (70, 65, 92),
}
