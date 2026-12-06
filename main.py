# -*- coding: utf-8 -*-
"""
NGHÊ VƯƠNG - HẮC ÁM
File khởi chạy chính (main.py).

Cài đặt:
    pip install -r requirements.txt

Chạy:
    python main.py                  # dùng camera mặc định
    python main.py --camera 1       # chọn camera khác
    python main.py --keyboard       # chơi bằng bàn phím (không cần camera)
    python main.py --skip-intro     # vào thẳng menu chọn chiến binh
"""

import argparse
import sys

import pygame

from battle import BattleScene
from config import FPS, H, INTRO_VIDEO_FILE, W
from leaderboard import Leaderboard
from renderer import build_background
from screens import LoseScreen, MenuScreen, ReadyScreen, TutorialPopup, VideoIntroScreen, WinScreen
from tracker import CameraThread, HAS_MEDIAPIPE, MP_NOTE
from ui_components import make_font


def poll_input(cam, keyboard_events):
    inp = {
        "present": False,
        "hips_ok": True,
        "legs_ok": True,
        "is_moving": False,
        "move": 0.0,
        "block": False,
        "guard": False,
        "duck": False,
        "punches": 0,
        "heavy": False,
        "heavies": 0,
        "ulti": False,
        "ulti_step": 0,
    }
    if cam is not None:
        snap = cam.tracker.snapshot()
        inp.update(snap)
        # Đồng bộ cờ phòng thủ giữa guard và block
        if inp.get("guard") or inp.get("block"):
            inp["block"] = True
            inp["guard"] = True
        # Đồng bộ cờ đòn đánh mạnh (heavy / heavies)
        if inp.get("heavy") and not inp.get("heavies"):
            inp["heavies"] = 1
        elif inp.get("heavies", 0) > 0:
            inp["heavy"] = True

    keys = pygame.key.get_pressed()
    if keys[pygame.K_k]:
        inp["block"] = True
        inp["guard"] = True
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        inp["duck"] = True
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        inp["move"] = -1.6
        inp["is_moving"] = True
    elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        inp["move"] = 1.6
        inp["is_moving"] = True

    inp["punches"] += keyboard_events.count("punch")
    heavy_kb = keyboard_events.count("heavy")
    if heavy_kb > 0:
        inp["heavies"] += heavy_kb
        inp["heavy"] = True
    if "ulti" in keyboard_events:
        inp["ulti"] = True
    return inp


def main():
    parser = argparse.ArgumentParser(description="Nghê Vương - Hắc Ám (Motion Boss Fight)")
    parser.add_argument("--camera", type=int, default=0, help="Chỉ số camera (mặc định 0)")
    parser.add_argument("--keyboard", action="store_true", help="Chơi bằng bàn phím, không dùng camera")
    parser.add_argument("--video", type=str, default=INTRO_VIDEO_FILE, help="Đường dẫn file video intro .mp4")
    parser.add_argument("--skip-intro", action="store_true", help="Bỏ qua màn hình Video intro")
    args = parser.parse_args()

    keyboard_only = args.keyboard
    notice = ""
    if not keyboard_only and not HAS_MEDIAPIPE:
        notice = (
            "Không nạp được mediapipe (%s). Cài bằng: pip install mediapipe -> tạm dùng chế độ bàn phím."
            % (MP_NOTE or "chưa cài")
        )
        print(notice)
        keyboard_only = True

    pygame.init()
    pygame.display.set_caption("Nghê Vương - Hắc Ám | Đánh Boss Bằng Chuyển Động")
    screen = pygame.display.set_mode((W, H))
    clock = pygame.time.Clock()

    fonts = {
        "xs": make_font(14),
        "sm": make_font(17),
        "md": make_font(22, True),
        "lg": make_font(36, True),
        "big": make_font(56, True),
        "huge": make_font(86, True),
    }

    cam = None
    if not keyboard_only:
        cam = CameraThread(args.camera)
        cam.start()

    bg = build_background()
    leaderboard = Leaderboard()

    # Khởi tạo toàn bộ các màn hình theo luồng Figma
    video_screen = VideoIntroScreen(fonts, args.video)
    menu_screen = MenuScreen(bg, fonts)
    tutorial_popup = TutorialPopup(fonts)
    ready_screen = ReadyScreen(bg, fonts, cam, keyboard_only)
    battle_scene = BattleScene(bg, fonts, menu_screen.selected_character, cam, keyboard_only)
    lose_screen = LoseScreen(fonts)
    win_screen = WinScreen(fonts, leaderboard)

    state = "menu" if args.skip_intro else "video"
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        mouse_pos = pygame.mouse.get_pos()
        kb_events = []

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            # Popup 03: Hướng dẫn thao tác ưu tiên xử lý sự kiện khi đang mở
            if tutorial_popup.visible:
                tutorial_popup.handle_event(event)
                continue

            # Phím tắt chung
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F1:
                    battle_scene.show_debug = not battle_scene.show_debug
                elif event.key == pygame.K_h and state in ("menu", "ready", "battle"):
                    tutorial_popup.open()
                    continue

            if state == "video":
                nxt = video_screen.handle_event(event)
                if nxt == "menu":
                    state = "menu"
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    video_screen.close()
                    state = "menu"

            elif state == "menu":
                nxt = menu_screen.handle_event(event)
                if nxt == "open_tutorial":
                    tutorial_popup.open()
                elif nxt == "video":
                    video_screen = VideoIntroScreen(fonts, args.video)
                    state = "video"
                elif nxt == "ready":
                    ready_screen.reset()
                    state = "ready"
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            elif state == "ready":
                nxt = ready_screen.handle_event(event)
                if nxt == "menu":
                    state = "menu"
                elif nxt == "open_tutorial":
                    tutorial_popup.open()
                elif nxt == "battle":
                    battle_scene.reset(menu_screen.selected_character)
                    state = "battle"

            elif state == "battle":
                if battle_scene.btn_help.clicked(event):
                    tutorial_popup.open()
                elif battle_scene.btn_menu.clicked(event):
                    state = "menu"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        state = "menu"
                    elif event.key == pygame.K_j:
                        kb_events.append("punch")
                    elif event.key == pygame.K_l:
                        kb_events.append("heavy")
                    elif event.key == pygame.K_u:
                        kb_events.append("ulti")
                    elif event.key == pygame.K_c and cam:
                        cam.tracker.recalibrate()
                    elif event.key == pygame.K_r:
                        battle_scene.reset(menu_screen.selected_character)

            elif state == "lose":
                nxt = lose_screen.handle_event(event)
                if nxt == "retry":
                    battle_scene.reset(menu_screen.selected_character)
                    state = "battle"
                elif nxt == "menu":
                    state = "menu"

            elif state == "win":
                nxt = win_screen.handle_event(event)
                if nxt == "retry":
                    battle_scene.reset(menu_screen.selected_character)
                    state = "battle"
                elif nxt == "menu":
                    state = "menu"

        if not running:
            break

        inp = poll_input(cam, kb_events)

        # Cập nhật logic theo màn hình hiện tại (tạm dừng nếu popup hướng dẫn đang mở)
        if not tutorial_popup.visible:
            if state == "video":
                if video_screen.update(dt) == "menu":
                    state = "menu"
            elif state == "menu":
                menu_screen.update(dt)
            elif state == "ready":
                if ready_screen.update(dt, inp) == "battle":
                    battle_scene.reset(menu_screen.selected_character)
                    state = "battle"
            elif state == "battle":
                res = battle_scene.update(dt, inp)
                if res == "lose":
                    state = "lose"
                elif res == "win":
                    win_screen.open(battle_scene.get_stats())
                    state = "win"

        # Vẽ màn hình
        if state == "video":
            video_screen.draw(screen, mouse_pos)
        elif state == "menu":
            menu_screen.draw(screen, mouse_pos)
        elif state == "ready":
            ready_screen.draw(screen, mouse_pos, menu_screen.selected_character, notice)
        elif state == "battle":
            battle_scene.draw(screen, mouse_pos)
        elif state == "lose":
            battle_scene.draw(screen, (-1, -1))
            lose_screen.draw(screen, mouse_pos, battle_scene.get_stats())
        elif state == "win":
            battle_scene.draw(screen, (-1, -1))
            win_screen.draw(screen, mouse_pos)

        tutorial_popup.draw(screen, mouse_pos)
        pygame.display.flip()

    video_screen.close()
    if cam:
        cam.stop()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
