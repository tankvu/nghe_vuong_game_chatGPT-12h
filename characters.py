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
    max_hp: int = 100
    punch_damage: int = 15
    ulti_damage: int = 260
    move_speed_mul: float = 1.0


CHARACTERS = [
    CharacterDef(
        id="default_ink",
        name="HỌA SĨ MỰC",
        title="Chiến Binh Mặc Định",
        description="Nhân vật mặc định sử dụng bút mực ma thuật. Giơ một tay lên rồi hạ xuống để tung vệt mực, có thể đánh khi đang di chuyển; đặt chéo tay trước ngực để tạo khiên hộ thể.",
        weapon_desc="Vệt mực ngũ sắc (15 ST)",
        ulti_desc="Bão Mực Ánh Sáng (260 ST + Choáng 3s)",
        unlocked=True,
        jacket_color=(28, 48, 92),
        jacket_dark=(20, 34, 68),
        pack_color=(205, 188, 150),
        pack_border=(150, 135, 105),
        accent_color=(110, 236, 255),
        max_hp=100,
        punch_damage=15,
        ulti_damage=260,
        move_speed_mul=1.0,
    ),
    CharacterDef(
        id="fire_warrior",
        name="HỎA LONG SỨ",
        title="Sắp ra mắt",
        description="Chiến binh hệ Hỏa chuyên dồn sát thương bùng nổ. (Chưa mở khóa — sẽ cập nhật sau).",
        weapon_desc="Hỏa Cầu Liên Kích",
        ulti_desc="Thiên Hỏa Phần Thành",
        unlocked=False,
        jacket_color=(135, 38, 34),
        jacket_dark=(92, 24, 22),
        pack_color=(230, 150, 60),
        pack_border=(155, 85, 25),
        accent_color=(255, 130, 60),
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
