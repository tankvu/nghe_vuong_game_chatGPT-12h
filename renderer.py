# -*- coding: utf-8 -*-
"""Vẽ nền sân đấu, Boss Nghê Vương, nhân vật người chơi và vòng lửa."""

import math
import random

import pygame

from config import FIRE_ZONE_R, H, PLAYER_X, PLAYER_Y, W
from ui_components import glow_circle, lerp, star_points


def build_background():
    bg = pygame.Surface((W, H))
    for y in range(H):
        k = y / H
        pygame.draw.line(
            bg,
            (int(22 + 30 * k), int(18 + 22 * k), int(46 + 40 * k)),
            (0, y),
            (W, y),
        )
    rnd = random.Random(7)
    for x in range(-40, W + 60, 90):
        for _ in range(4):
            pygame.draw.circle(
                bg,
                (20, 26, 44),
                (x + rnd.randint(-30, 30), rnd.randint(110, 240)),
                rnd.randint(45, 80),
            )
    # Tường & cổng đình
    pygame.draw.rect(bg, (98, 52, 72), (150, 250, 980, 200))
    pygame.draw.rect(bg, (70, 36, 56), (150, 250, 980, 14))
    pygame.draw.polygon(bg, (120, 50, 60), [(400, 215), (880, 215), (840, 150), (440, 150)])
    pygame.draw.polygon(bg, (90, 36, 48), [(400, 215), (880, 215), (880, 228), (400, 228)])
    pygame.draw.rect(bg, (38, 28, 52), (550, 260, 180, 190))
    pygame.draw.rect(bg, (150, 150, 172), (500, 228, 50, 222))
    pygame.draw.rect(bg, (150, 150, 172), (730, 228, 50, 222))
    # Hai mái đình hai bên
    pygame.draw.rect(bg, (84, 42, 60), (0, 300, 150, 150))
    pygame.draw.polygon(bg, (130, 50, 60), [(0, 235), (225, 305), (0, 312)])
    pygame.draw.rect(bg, (84, 42, 60), (W - 150, 300, 150, 150))
    pygame.draw.polygon(bg, (130, 50, 60), [(W, 235), (W - 225, 305), (W, 312)])
    # Sân gạch
    pygame.draw.rect(bg, (62, 54, 96), (0, 450, W, H - 450))
    for y in (450, 470, 497, 533, 582, 646, 720):
        pygame.draw.line(bg, (44, 38, 72), (0, y), (W, y), 2)
    for i in range(-14, 15):
        pygame.draw.line(bg, (44, 38, 72), (640 + i * 34, 450), (640 + i * 150, H), 2)
    # Tối dần ở mép dưới để nổi HUD
    shade = pygame.Surface((W, 120), pygame.SRCALPHA)
    for i in range(120):
        pygame.draw.line(shade, (0, 0, 0, int(110 * i / 120)), (0, i), (W, i))
    bg.blit(shade, (0, H - 120))
    return bg


def render_boss(t, boss_state, boss_attack, boss_timer, tele_total, boss_stun, boss_flash):
    S = pygame.Surface((760, 620), pygame.SRCALPHA)
    cx = 380
    bob = math.sin(t * 2.0) * 6
    stun = boss_stun > 0
    prog = (1.0 - boss_timer / tele_total) if boss_state == "telegraph" else 0.0

    lf = [cx - 290, 430 + bob]
    rf = [cx + 290, 430 + bob]
    head_dy = 0.0
    mouth_open = 0.0
    if boss_state == "telegraph" and boss_attack == "slam":
        k = 1 - (1 - prog) ** 3
        rf = [lerp(cx + 290, cx + 170, k), lerp(430 + bob, 70, k)]
    elif boss_state == "telegraph" and boss_attack == "fire":
        mouth_open = prog
        head_dy = -18 * prog
    elif boss_state == "strike" and boss_attack == "slam":
        sp = 1 - boss_timer / 0.7
        if sp < 0.2:
            k = sp / 0.2
            rf = [lerp(cx + 170, cx + 110, k), lerp(70, 520, k)]
        elif sp < 0.6:
            rf = [cx + 110, 520]
        else:
            k = (sp - 0.6) / 0.4
            rf = [lerp(cx + 110, cx + 290, k), lerp(520, 430 + bob, k)]
    elif boss_state == "strike" and boss_attack == "fire":
        mouth_open = 1.0
        head_dy = -18
    if stun:
        head_dy = 16
        lf[1] += 20
        rf[1] += 20

    body, edge = (30, 30, 42), (66, 60, 90)
    pygame.draw.ellipse(S, body, (cx - 250, 200 + bob, 500, 400))
    pygame.draw.ellipse(S, edge, (cx - 250, 200 + bob, 500, 400), 4)
    for sgn, fist in ((-1, lf), (1, rf)):
        sh = (cx + sgn * 190, 270 + bob)
        pygame.draw.line(S, body, sh, fist, 76)
        pygame.draw.circle(S, body, (int(sh[0]), int(sh[1])), 52)
        fc = (int(fist[0]), int(fist[1]))
        pygame.draw.circle(S, body, fc, 58)
        pygame.draw.circle(S, edge, fc, 58, 4)
        for k in (-1, 0, 1):
            pygame.draw.circle(S, (44, 44, 60), (fc[0] + k * 22, fc[1] + 34), 12)
    # Vòng cổ vàng
    for i in range(11):
        a = math.pi * (0.1 + 0.8 * i / 10)
        pygame.draw.circle(
            S,
            (160, 128, 56),
            (int(cx + math.cos(a) * 125), int(250 + bob + math.sin(a) * 38)),
            13,
        )
    # Bờm
    hy = 70 + bob + head_dy
    hc = (cx, hy + 100)
    for i in range(15):
        a = math.pi * (1.0 + i / 14)
        tip = (hc[0] + math.cos(a) * 175, hc[1] + math.sin(a) * 150)
        b1 = (hc[0] + math.cos(a - 0.14) * 105, hc[1] + math.sin(a - 0.14) * 95)
        b2 = (hc[0] + math.cos(a + 0.14) * 105, hc[1] + math.sin(a + 0.14) * 95)
        pygame.draw.polygon(S, (24, 24, 36), [b1, tip, b2])
    pygame.draw.ellipse(S, (38, 38, 52), (cx - 115, hy, 230, 205))
    pygame.draw.ellipse(S, edge, (cx - 115, hy, 230, 205), 3)
    pygame.draw.circle(S, (38, 38, 52), (cx - 98, int(hy + 18)), 28)
    pygame.draw.circle(S, (38, 38, 52), (cx + 98, int(hy + 18)), 28)
    # Mắt
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 48, int(hy + 82)
        if stun:
            pygame.draw.circle(S, (240, 240, 240), (ex, ey), 22)
            for r in (18, 12, 6):
                pygame.draw.circle(S, (30, 30, 40), (ex, ey), r, 3)
        else:
            pygame.draw.circle(S, (255, 244, 200), (ex, ey), 19)
            pygame.draw.circle(S, (220, 50, 30), (ex, ey), 9)
            pygame.draw.line(S, (14, 14, 22), (ex - sgn * 26, ey - 12), (ex + sgn * 20, ey - 22), 8)
    # Mõm
    pygame.draw.ellipse(S, (50, 50, 66), (cx - 58, hy + 108, 116, 74))
    pygame.draw.circle(S, (20, 20, 28), (cx - 18, int(hy + 125)), 7)
    pygame.draw.circle(S, (20, 20, 28), (cx + 18, int(hy + 125)), 7)
    if mouth_open > 0:
        mh = 14 + 56 * mouth_open
        pygame.draw.ellipse(S, (120, 22, 18), (cx - 46, hy + 150, 92, mh))
        glow = int(10 + 34 * mouth_open)
        pygame.draw.circle(S, (255, 150, 40), (cx, int(hy + 150 + mh * 0.55)), glow)
        pygame.draw.circle(S, (255, 230, 120), (cx, int(hy + 150 + mh * 0.55)), glow // 2)
        for k in range(-2, 3):
            pygame.draw.polygon(
                S,
                (240, 240, 240),
                [(cx + k * 17 - 6, hy + 152), (cx + k * 17 + 6, hy + 152), (cx + k * 17, hy + 168)],
            )
    else:
        pygame.draw.line(S, (16, 16, 24), (cx - 36, hy + 160), (cx + 36, hy + 160), 5)
    if stun:
        for i in range(5):
            a = t * 3 + i * math.tau / 5
            pygame.draw.polygon(
                S,
                (255, 216, 70),
                star_points(cx + math.cos(a) * 120, hy - 8 + math.sin(a) * 26, 13, rot=a),
            )
    if boss_flash > 0:
        S.fill((150, 150, 150, 0), special_flags=pygame.BLEND_RGB_ADD)
    return S


def render_player(
    character,
    t=0.0,
    block=False,
    ulti_anim=0.0,
    punch_anim=0.0,
    punch_hand=0,
    hurt=0.0,
    is_moving=False,
    facing_front=False,
):
    """Vẽ nhân vật (dùng cho cả trận đấu và thẻ xem trước trong Menu chọn chiến binh)."""
    S = pygame.Surface((260, 300), pygame.SRCALPHA)
    cx, feet = 130, 285
    leg_h = 62
    hip_y = feet - leg_h
    body_h = 74
    sh_y = hip_y - body_h
    head_c = (cx, int(sh_y - 28))

    jacket = character.jacket_color
    jacket_d = character.jacket_dark

    # Lá chắn năng lượng khi đặt chéo tay trước ngực (THỦ)
    if block:
        glow_circle(S, (cx, int(sh_y + 20)), 86, (90, 220, 255, 72))
        pygame.draw.circle(S, (150, 240, 255, 210), (cx, int(sh_y + 20)), 86, 4)
        # Biểu tượng chữ X năng lượng
        pygame.draw.line(S, (190, 250, 255, 190), (cx - 34, int(sh_y - 10)), (cx + 34, int(sh_y + 52)), 5)
        pygame.draw.line(S, (190, 250, 255, 190), (cx + 34, int(sh_y - 10)), (cx - 34, int(sh_y + 52)), 5)

    if ulti_anim > 0:
        glow_circle(S, (cx, int(sh_y)), 110, (255, 210, 80, 75))

    # Chân + giày (có hoạt ảnh bước chân khi đang di chuyển)
    step_l = math.sin(t * 14.0) * 10 if is_moving else 0.0
    step_r = -step_l
    for sgn, st in ((-1, step_l), (1, step_r)):
        lx = cx + sgn * 16 - 11
        ly = hip_y + min(0, st)
        lh = max(36, leg_h - abs(st) * 0.5)
        pygame.draw.rect(S, (36, 36, 54), (lx, ly, 22, lh), border_radius=5)
        pygame.draw.ellipse(S, (235, 235, 240), (cx + sgn * 16 - 16, ly + lh - 10, 32, 16))

    # Thân
    pygame.draw.rect(S, jacket, (cx - 34, sh_y, 68, body_h + 4), border_radius=14)
    pygame.draw.rect(S, jacket_d, (cx - 34, hip_y - 8, 68, 12), border_radius=6)
    if not facing_front:
        # Balo sau lưng
        pygame.draw.rect(S, character.pack_color, (cx - 22, sh_y + 8, 44, body_h - 14), border_radius=8)
        pygame.draw.rect(S, character.pack_border, (cx - 22, sh_y + 8, 44, body_h - 14), 3, border_radius=8)
    else:
        # Áo mặt trước khi xem trong menu
        pygame.draw.line(S, character.accent_color, (cx, sh_y + 8), (cx, hip_y - 6), 4)

    # Đầu
    skin = (236, 190, 150)
    if facing_front:
        pygame.draw.circle(S, skin, head_c, 25)
        pygame.draw.arc(S, (26, 26, 38), (head_c[0] - 26, head_c[1] - 27, 52, 34), 0, math.pi, 10)
        pygame.draw.circle(S, (24, 24, 34), (head_c[0] - 9, head_c[1] - 2), 3)
        pygame.draw.circle(S, (24, 24, 34), (head_c[0] + 9, head_c[1] - 2), 3)
    else:
        pygame.draw.circle(S, jacket, head_c, 27)
        pygame.draw.circle(S, (26, 26, 38), (head_c[0], head_c[1] - 5), 22)

    # Tay
    shl, shr = (cx - 38, sh_y + 12), (cx + 38, sh_y + 12)

    def arm(sh, hand):
        pygame.draw.line(S, jacket, sh, hand, 16)
        pygame.draw.circle(S, skin, (int(hand[0]), int(hand[1])), 10)

    if ulti_anim > 0:
        arm(shl, (cx - 26, sh_y - 100))
        arm(shr, (cx + 26, sh_y - 100))
    elif block:
        # Hai tay bắt chéo trước ngực (hình chữ X)
        arm(shl, (cx + 24, sh_y + 38))
        arm(shr, (cx - 24, sh_y + 38))
    elif punch_anim > 0:
        k = 1 - punch_anim / 0.25
        punch_sh = shr if punch_hand else shl
        other_sh = shl if punch_hand else shr
        sgn = 1 if punch_hand else -1
        arm(other_sh, (other_sh[0] - sgn * 6, sh_y + 30))
        arm(punch_sh, (punch_sh[0] - sgn * 10 * (1 - k), lerp(sh_y - 95, sh_y + 40, k)))
    else:
        sway = math.sin(t * 14.0) * 14 if is_moving else 0.0
        arm(shl, (cx - 44, hip_y + 4 + sway))
        arm(shr, (cx + 44, hip_y + 4 - sway))

    if hurt > 0 and int(t * 30) % 2 == 0:
        S.fill((140, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return S


def draw_fire_zone(w, t, boss_attack, boss_state, boss_timer, tele_total, boss_stun, fire_zone_x, p_off):
    if boss_attack != "fire" or boss_state not in ("telegraph", "strike") or boss_stun > 0:
        return
    r = FIRE_ZONE_R
    cx, cy = int(fire_zone_x), PLAYER_Y - 30
    prog = (1 - boss_timer / tele_total) if boss_state == "telegraph" else 1.0
    px = PLAYER_X + p_off
    inside = abs(px - cx) < r - 8
    col = (255, 70, 40) if inside else (90, 255, 140)
    if boss_state == "strike":
        col = (255, 150, 40)
    pulse = 0.5 + 0.5 * math.sin(t * 14)
    eh = int(2 * r * 0.34)
    layer = pygame.Surface((2 * r + 40, eh + 40), pygame.SRCALPHA)
    c = (layer.get_width() // 2, layer.get_height() // 2)
    full = pygame.Rect(0, 0, 2 * r, eh)
    full.center = c
    pygame.draw.ellipse(layer, col + (60,), full)
    inner = pygame.Rect(0, 0, int(2 * r * prog) + 2, int(eh * prog) + 2)
    inner.center = c
    pygame.draw.ellipse(layer, col + (int(90 + 70 * pulse),), inner)
    pygame.draw.ellipse(layer, col + (235,), full, 5)
    w.blit(layer, (cx - layer.get_width() // 2, cy - layer.get_height() // 2))
    if boss_state == "strike":
        for _ in range(16):
            fx_ = cx + random.randint(-r, r)
            fy_ = cy - random.randint(0, 70)
            pygame.draw.circle(
                w,
                random.choice([(255, 120, 30), (255, 200, 70), (255, 70, 20)]),
                (fx_, fy_),
                random.randint(8, 22),
            )
