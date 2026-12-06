# -*- coding: utf-8 -*-
"""
Danh sách chiến binh.
Hiện tại chỉ mở khóa nhân vật mặc định; các nhân vật khác để sẵn khung cấu trúc
để dễ dàng chỉnh sửa và mở khóa sau này.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class CharacterDef:
    id: str
    name: str
    title: str
    description: str
    weapon_desc: str
    ulti_desc: str
    unlocked: bool
    # Bảng màu hiển thị nhân vật (dễ thay bằng sprite PNG sau này)
    jacket_color: Tuple[int, int, int]
    jacket_dark: Tuple[int, int, int]
    pack_color: Tuple[int, int, int]
    pack_border: Tuple[int, int, int]
    accent_color: Tuple[int, int, int]
    # Chỉ số cơ bản
    max_hp: int = 450
    punch_damage: int = 45
    heavy_damage: int = 110
    ulti_damage: int = 450
    move_speed_mul: float = 1.0
    heavy_desc: str = "Đòn Trọng Kích"
    normal_skill_type: str = "ink"
    heavy_skill_type: str = "ink_slash"
    ulti_skill_type: str = "ink_storm"


CHARACTERS = [
    CharacterDef(
        id="default_ink",
        name="HỌA SĨ MỰC",
        title="Chiến Binh Mặc Định",
        description="Nhân vật mặc định sử dụng bút mực ma thuật. Giơ một tay lên rồi hạ xuống để tung vệt mực, có thể đánh khi đang di chuyển; đặt chéo tay trước ngực để tạo khiên hộ thể.",
        weapon_desc="Vệt mực ngũ sắc (45 ST)",
        heavy_desc="Sóng Mực Xoáy (110 ST)",
        ulti_desc="Bão Mực Ánh Sáng (450 ST + Choáng 3s)",
        unlocked=True,
        jacket_color=(28, 48, 92),
        jacket_dark=(20, 34, 68),
        pack_color=(205, 188, 150),
        pack_border=(150, 135, 105),
        accent_color=(110, 236, 255),
        max_hp=450,
        punch_damage=45,
        heavy_damage=110,
        ulti_damage=450,
        move_speed_mul=1.0,
        normal_skill_type="ink",
        heavy_skill_type="ink_slash",
        ulti_skill_type="ink_storm",
    ),
    CharacterDef(
        id="arch_student",
        name="SINH VIÊN KIẾN TRÚC",
        title="Kiến Trúc Sư Tập Sự",
        description="Chiến binh kỹ thuật sở hữu lượng máu cao và vũ khí hình học: phi thước kẻ, vung compa lớn và thả cả tòa nhà xuống đầu Boss.",
        weapon_desc="Phi Thước Kẻ (30 ST)",
        heavy_desc="Compa / Ê-ke Lớn (75 ST)",
        ulti_desc="Thả Tòa Nhà (320 ST + Choáng 3s)",
        unlocked=True,
        jacket_color=(42, 82, 114),
        jacket_dark=(26, 52, 74),
        pack_color=(232, 224, 200),
        pack_border=(168, 152, 118),
        accent_color=(255, 196, 64),
        max_hp=700,
        punch_damage=30,
        heavy_damage=75,
        ulti_damage=320,
        move_speed_mul=1.0,
        normal_skill_type="ruler",
        heavy_skill_type="compass",
        ulti_skill_type="building",
    ),
    CharacterDef(
        id="thunder_blade",
        name="LÔI KIẾM KHÁCH",
        title="Sắp ra mắt",
        description="Kiếm khách tốc độ cao với khả năng phản đòn chớp nhoáng. (Chưa mở khóa — sẽ cập nhật sau).",
        weapon_desc="Trảm Lôi Tốc Độ",
        ulti_desc="Cửu Thiên Lôi Kiếm",
        unlocked=False,
        jacket_color=(62, 36, 118),
        jacket_dark=(42, 22, 82),
        pack_color=(165, 190, 240),
        pack_border=(95, 120, 175),
        accent_color=(195, 140, 255),
    ),
    CharacterDef(
        id="jade_guardian",
        name="NGỌC BÍCH HỘ VỆ",
        title="Sắp ra mắt",
        description="Hộ vệ phòng thủ vững chắc với lá chắn linh thạch. (Chưa mở khóa — sẽ cập nhật sau).",
        weapon_desc="Linh Thạch Chấn",
        ulti_desc="Bất Hoại Kim Cương",
        unlocked=False,
        jacket_color=(24, 96, 78),
        jacket_dark=(16, 66, 54),
        pack_color=(175, 230, 195),
        pack_border=(85, 150, 115),
        accent_color=(100, 245, 175),
    ),
]


def get_default_character() -> CharacterDef:
    return CHARACTERS[0]
