# -*- coding: utf-8 -*-
"""
Nhận diện toàn thân bằng MediaPipe Pose (bao gồm cả PHẦN CHÂN):
- Theo dõi chân (đầu gối, cổ chân, bàn chân) để xác định vị trí né và trạng thái đang di chuyển.
- Đánh thường chỉ dựa vào chuyển động một tay: giơ tay lên rồi hạ tay xuống.
- Có thể đánh thường đồng thời với di chuyển; tracking chân chỉ phục vụ di chuyển và né.
- Đặt chéo 2 tay trước ngực (hình chữ X trước ngực): kích hoạt phòng thủ.
- Giơ 2 tay cao qua đầu: kích hoạt Ulti.
"""

from collections import deque
import math
import os
import sys
import threading
import time
import traceback
import urllib.request

import cv2
import numpy as np

from config import (
    BLOCK_CHEST_Y_MAX,
    BLOCK_CHEST_Y_MIN,
    BLOCK_HOLD,
    BLOCK_RELEASE,
    BODY_SPEED_THR,
    FOOT_STEP_SPEED_THR,
    HAND_DOWN_PUNCH_Y,
    HAND_UP_PUNCH_Y,
    LEG_SPEED_THR,
    MODEL_FILE,
    MODEL_URL,
    MOVE_HISTORY_SEC,
    MOVE_STOP_HOLD,
    PREVIEW_H,
    PREVIEW_W,
    PUNCH_DOWN_VEL_THR,
    PUNCH_MAX_DUR,
    PUNCH_MIN_DUR,
    PUNCH_TRACKER_CD,
    SKELETON_LEGS,
    SKELETON_UPPER,
    STEP_LIFT_DELTA_THR,
    ULTI_ABOVE_NOSE,
    ULTI_HOLD,
)

# Hỗ trợ cả hai phiên bản MediaPipe (solutions cũ và tasks mới)
MP_BACKEND = None
MP_NOTE = ""
mp = mp_python = mp_vision = None
try:
    import mediapipe as mp

    try:
        _ = mp.solutions.pose
        MP_BACKEND = "solutions"
    except Exception:
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision

        MP_BACKEND = "tasks"
except Exception as _ex:
    MP_NOTE = "%s: %s" % (type(_ex).__name__, _ex)
HAS_MEDIAPIPE = MP_BACKEND is not None


def _ccw(ax, ay, bx, by, cx, cy):
    return (cy - ay) * (bx - ax) > (by - ay) * (cx - ax)


def segments_intersect(p1, p2, p3, p4):
    """Kiểm tra 2 đoạn thẳng (cẳng tay trái và cẳng tay phải) có cắt chéo nhau không."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    return (
        _ccw(x1, y1, x3, y3, x4, y4) != _ccw(x2, y2, x3, y3, x4, y4)
        and _ccw(x1, y1, x2, y2, x3, y3) != _ccw(x1, y1, x2, y2, x4, y4)
    )


class GestureTracker:
    """Phân tích khung xương toàn thân (đầu, tay, thân, chân) ra lệnh điều khiển game."""

    def __init__(self):
        self.lock = threading.Lock()
        self.base = None  # [anchor_x, shoulder_y, hip_y]
        self.calib_until = 0.0

        # Trạng thái phòng thủ (chéo tay trước ngực)
        self.block_on = False
        self._block_t0 = None
        self._block_off_t0 = None

        # Trạng thái di chuyển (tracking phần chân)
        self.is_moving = False
        self._moving_until = 0.0
        self._hist = deque()  # (t, anchor_x, body_x, la_x, la_y, ra_x, ra_y, legs_ok)

        # Trạng thái Ulti
        self.ulti_t0 = None
        self.ulti_armed = True

        # Trạng thái đánh thường (độc lập với trạng thái di chuyển của chân)
        self.hand_up = {"L": False, "R": False}
        self.up_t0 = {"L": 0.0, "R": 0.0}
        self.up_valid = {"L": False, "R": False}
        self._prev_ry = {"L": None, "R": None}
        self._prev_t = None
        self.last_punch = 0.0

        self.punches = 0
        self.ultis = 0
        self.present = False
        self.hips_ok = False
        self.legs_ok = False
        self.move = 0.0
        self.debug = {}

    def recalibrate(self):
        with self.lock:
            self.base = None
            self._hist.clear()
            self.is_moving = False
            self._moving_until = 0.0

    def _reset_punch_state(self):
        for k in ("L", "R"):
            self.hand_up[k] = False
            self.up_valid[k] = False

    def _lost(self):
        with self.lock:
            self.present = False
            self.hips_ok = False
            self.legs_ok = False
            self.move = 0.0
            self.block_on = False
            self.is_moving = False
        self._block_t0 = None
        self._block_off_t0 = None
        self.ulti_t0 = None
        self._moving_until = 0.0
        self._hist.clear()
        self._prev_ry = {"L": None, "R": None}
        self._prev_t = None
        self._reset_punch_state()

    def update(self, lm, t):
        if lm is None:
            self._lost()
            return

        nose = lm[0]
        ls, rs = lm[11], lm[12]
        le, re = lm[13], lm[14]
        lw, rw = lm[15], lm[16]
        lh, rh = lm[23], lm[24]
        lk, rk = lm[25], lm[26]
        la, ra = lm[27], lm[28]

        sw = math.hypot(ls.x - rs.x, ls.y - rs.y)
        if min(ls.visibility, rs.visibility) < 0.3 or sw < 0.04:
            self._lost()
            return

        sx, sy = (ls.x + rs.x) / 2.0, (ls.y + rs.y) / 2.0
        hips_ok = min(lh.visibility, rh.visibility) > 0.3
        if hips_ok:
            hx, hy = (lh.x + rh.x) / 2.0, (lh.y + rh.y) / 2.0
            torso = max(math.hypot(sx - hx, sy - hy), 0.8 * sw)
        else:
            hx, hy = sx, None
            torso = 1.6 * sw

        # --- TRACKING PHẦN CHÂN (cổ chân ưu tiên, dự phòng đầu gối) ---
        ankles_ok = min(la.visibility, ra.visibility) > 0.35
        knees_ok = min(lk.visibility, rk.visibility) > 0.35
        legs_ok = ankles_ok or knees_ok

        if ankles_ok:
            fl_x, fl_y = la.x, la.y
            fr_x, fr_y = ra.x, ra.y
            leg_cx = (la.x + ra.x) / 2.0
        elif knees_ok:
            fl_x, fl_y = lk.x, lk.y
            fr_x, fr_y = rk.x, rk.y
            leg_cx = (lk.x + rk.x) / 2.0
        else:
            fl_x, fl_y = hx, (hy if hy is not None else sy + torso)
            fr_x, fr_y = hx, (hy if hy is not None else sy + torso)
            leg_cx = hx

        # Trục vị trí nhân vật: khi thấy chân, ưu tiên chân + hông để bước né cực chuẩn
        if legs_ok:
            anchor_x = 0.55 * leg_cx + 0.25 * hx + 0.20 * sx
        elif hips_ok:
            anchor_x = 0.60 * hx + 0.40 * sx
        else:
            anchor_x = sx

        # --- HIỆU CHỈNH TƯ THẾ ĐỨNG GIỮA (1 giây đầu) ---
        if self.base is None:
            self.base = [anchor_x, sy, hy]
            self.calib_until = t + 1.0
        elif t < self.calib_until:
            self.base[0] += (anchor_x - self.base[0]) * 0.3
            self.base[1] += (sy - self.base[1]) * 0.3
            if hy is not None:
                self.base[2] = hy if self.base[2] is None else self.base[2] + (hy - self.base[2]) * 0.3
        elif self.base[2] is None and hy is not None:
            self.base[2] = hy

        move = (anchor_x - self.base[0]) / sw

        # --- PHÁT HIỆN NGƯỜI CHƠI CÓ ĐANG DI CHUYỂN CHÂN HAY KHÔNG ---
        self._hist.append((t, leg_cx, sx, fl_x, fl_y, fr_x, fr_y, legs_ok))
        while len(self._hist) > 2 and (t - self._hist[0][0]) > MOVE_HISTORY_SEC:
            self._hist.popleft()

        leg_speed = 0.0
        foot_step_speed = 0.0
        body_speed = 0.0
        step_lift_delta = 0.0
        if len(self._hist) >= 2:
            t0, lcx0, sx0, flx0, fly0, frx0, fry0, lok0 = self._hist[0]
            dt_win = max(t - t0, 1e-3)
            body_speed = abs(sx - sx0) / (sw * dt_win)
            if legs_ok and lok0:
                leg_speed = abs(leg_cx - lcx0) / (sw * dt_win)
                sp_l = math.hypot(fl_x - flx0, fl_y - fly0) / (sw * dt_win)
                sp_r = math.hypot(fr_x - frx0, fr_y - fry0) / (sw * dt_win)
                foot_step_speed = max(sp_l, sp_r)
                lift_now = abs(fl_y - fr_y) / sw
                lift_old = abs(fly0 - fry0) / sw
                step_lift_delta = abs(lift_now - lift_old)

        moving_now = (
            (legs_ok and (
                leg_speed > LEG_SPEED_THR
                or foot_step_speed > FOOT_STEP_SPEED_THR
                or step_lift_delta > STEP_LIFT_DELTA_THR
            ))
            or body_speed > BODY_SPEED_THR
        )

        if moving_now:
            self._moving_until = t + MOVE_STOP_HOLD
        is_moving = moving_now or (t < self._moving_until)

        # Chỉ tự hiệu chỉnh nhẹ khi đang đứng yên gần giữa sân
        if t >= self.calib_until and not is_moving and abs(move) < 0.25:
            self.base[0] += (anchor_x - self.base[0]) * 0.008
            self.base[1] += (sy - self.base[1]) * 0.008

        # --- PHÂN TÍCH TƯ THẾ HAI TAY ---
        wl_ok, wr_ok = lw.visibility > 0.38, rw.visibility > 0.38
        el_ok, er_ok = le.visibility > 0.32, re.visibility > 0.32

        nose_ry = (nose.y - sy) / sw
        ryl = (lw.y - sy) / sw
        ryr = (rw.y - sy) / sw
        rtl = (lw.y - sy) / torso
        rtr = (rw.y - sy) / torso

        # Vận tốc dọc cổ tay (dương = vung đi xuống nhanh)
        dt_frame = (t - self._prev_t) if self._prev_t is not None else 0.0
        vy_l = vy_r = 0.0
        if dt_frame > 1e-3:
            if wl_ok and self._prev_ry["L"] is not None:
                vy_l = (ryl - self._prev_ry["L"]) / dt_frame
            if wr_ok and self._prev_ry["R"] is not None:
                vy_r = (ryr - self._prev_ry["R"]) / dt_frame
        self._prev_ry["L"] = ryl if wl_ok else None
        self._prev_ry["R"] = ryr if wr_ok else None
        self._prev_t = t

        # --- ĐÒN THỦ: ĐẶT CHÉO TAY TRƯỚC NGỰC (HÌNH CHỮ X) ---
        in_chest_band = (
            BLOCK_CHEST_Y_MIN <= rtl <= BLOCK_CHEST_Y_MAX
            and BLOCK_CHEST_Y_MIN <= rtr <= BLOCK_CHEST_Y_MAX
            and lw.y > nose.y + 0.08 * sw
            and rw.y > nose.y + 0.08 * sw
        )
        inside_chest_x = (
            abs(lw.x - sx) < 0.88 * sw and abs(rw.x - sx) < 0.88 * sw
        )
        wrists_crossed = (lw.x - rw.x) * (ls.x - rs.x) < 0
        forearms_crossed = (
            el_ok
            and er_ok
            and segments_intersect((le.x, le.y), (lw.x, lw.y), (re.x, re.y), (rw.x, rw.y))
        )
        # Trường hợp hai cổ tay chồng sát ngay giữa ức khi bắt chéo, khuỷu tay mở rộng hơn cổ tay
        tight_x_overlap = (
            el_ok
            and er_ok
            and abs(lw.x - rw.x) < 0.24 * sw
            and abs(le.x - re.x) > abs(lw.x - rw.x) + 0.22 * sw
        )
        crossed_arms = forearms_crossed or wrists_crossed or tight_x_overlap
        block_pose = wl_ok and wr_ok and in_chest_band and inside_chest_x and crossed_arms

        if block_pose:
            self._block_off_t0 = None
            if self._block_t0 is None:
                self._block_t0 = t
            if not self.block_on and (t - self._block_t0) >= BLOCK_HOLD:
                self.block_on = True
        else:
            self._block_t0 = None
            if self.block_on:
                if self._block_off_t0 is None:
                    self._block_off_t0 = t
                elif (t - self._block_off_t0) >= BLOCK_RELEASE:
                    self.block_on = False
                    self._block_off_t0 = None

        # --- ULTI: GIƠ CẢ HAI TAY CAO QUA ĐẦU ---
        ulti_pose = (
            wl_ok
            and wr_ok
            and ryl < nose_ry - ULTI_ABOVE_NOSE
            and ryr < nose_ry - ULTI_ABOVE_NOSE
        )
        ulti_fired = 0
        if ulti_pose:
            if self.ulti_t0 is None:
                self.ulti_t0 = t
            if self.ulti_armed and (t - self.ulti_t0) >= ULTI_HOLD:
                ulti_fired = 1
                self.ulti_armed = False
        else:
            self.ulti_t0 = None
            self.ulti_armed = True

        # --- ĐÁNH THƯỜNG: CHỈ CẦN GIƠ MỘT TAY LÊN RỒI HẠ XUỐNG ---
        punched = 0
        if self.block_on or block_pose or ulti_pose:
            # Chỉ tạm ngắt đánh thường khi đang thủ hoặc thực hiện tư thế Ulti.
            # Chuyển động của chân không ảnh hưởng đến thao tác đánh bằng tay.
            self._reset_punch_state()
        else:
            if self.hand_up["L"] and self.hand_up["R"]:
                # Cả 2 tay cùng giơ lên -> tránh nhầm với Ulti
                self.up_valid["L"] = False
                self.up_valid["R"] = False

            # Ngưỡng giơ tay tự nhiên (ngang vai/ngực trên), nhận cả động tác hạ tay nhanh.
            for key, ok, ry, vy in (("L", wl_ok, ryl, vy_l), ("R", wr_ok, ryr, vy_r)):
                if not ok:
                    self.hand_up[key] = False
                    self.up_valid[key] = False
                    continue

                if not self.hand_up[key]:
                    if ry < HAND_UP_PUNCH_Y:
                        self.hand_up[key] = True
                        self.up_t0[key] = t
                        self.up_valid[key] = True
                else:
                    dropped = (ry > HAND_DOWN_PUNCH_Y) or (
                        vy > PUNCH_DOWN_VEL_THR and ry > HAND_UP_PUNCH_Y + 0.06
                    )
                    if dropped:
                        self.hand_up[key] = False
                        dur = t - self.up_t0[key]
                        if (
                            self.up_valid[key]
                            and PUNCH_MIN_DUR <= dur <= PUNCH_MAX_DUR
                            and (t - self.last_punch) >= PUNCH_TRACKER_CD
                            and not punched
                        ):
                            punched = 1
                            self.last_punch = t
                        self.up_valid[key] = False

        with self.lock:
            self.present = True
            self.hips_ok = hips_ok
            self.legs_ok = legs_ok
            self.is_moving = is_moving
            self.move = move
            self.punches += punched
            self.ultis += ulti_fired
            self.debug = {
                "hips_ok": hips_ok,
                "legs_ok": legs_ok,
                "ankles_ok": ankles_ok,
                "is_moving": is_moving,
                "leg_speed": leg_speed,
                "foot_step_speed": foot_step_speed,
                "body_speed": body_speed,
                "move": move,
                "block_pose": block_pose,
                "crossed_arms": crossed_arms,
                "forearms_crossed": forearms_crossed,
                "ulti_pose": ulti_pose,
                "rtl": rtl,
                "rtr": rtr,
                "up_L": self.hand_up["L"],
                "up_R": self.hand_up["R"],
                "ryl": ryl,
                "ryr": ryr,
            }

    def snapshot(self):
        with self.lock:
            punches, ultis = self.punches, self.ultis
            self.punches = 0
            self.ultis = 0
            return {
                "present": self.present,
                "hips_ok": self.hips_ok,
                "legs_ok": self.legs_ok,
                "is_moving": self.is_moving,
                "move": self.move,
                "block": self.block_on,
                "punches": punches,
                "ulti": ultis > 0,
            }


class CameraThread(threading.Thread):
    """Đọc camera + chạy MediaPipe Pose ở luồng riêng để giữ 60 FPS ổn định."""

    def __init__(self, index=0):
        super().__init__(daemon=True)
        self.index = index
        self.tracker = GestureTracker()
        self.running = True
        self.error = None
        self.status = "Đang khởi động camera..."
        self.frames = 0
        self._lock = threading.Lock()
        self._preview = None
        self._pose = None
        self._last_ts = 0
        self._t0 = time.time()

    def get_preview(self):
        with self._lock:
            return self._preview

    def _open_camera(self):
        if sys.platform.startswith("win"):
            backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
        elif sys.platform == "darwin":
            backends = [cv2.CAP_AVFOUNDATION, cv2.CAP_ANY]
        else:
            backends = [cv2.CAP_ANY]
        for be in backends:
            cap = cv2.VideoCapture(self.index, be)
            if not cap.isOpened():
                cap.release()
                continue
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            for _ in range(20):
                ok, _f = cap.read()
                if ok:
                    return cap
                time.sleep(0.1)
            cap.release()
        return None

    def _make_detector(self):
        if MP_BACKEND == "solutions":
            self._pose = mp.solutions.pose.Pose(
                model_complexity=1,
                smooth_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            return
        if not os.path.exists(MODEL_FILE):
            self.status = "Đang tải mô hình nhận diện (khoảng 6 MB)..."
            try:
                urllib.request.urlretrieve(MODEL_URL, MODEL_FILE + ".part")
                os.replace(MODEL_FILE + ".part", MODEL_FILE)
            except Exception as ex:
                raise RuntimeError(
                    "Không tải được mô hình (%s). Tải tại %s và đặt vào thư mục game."
                    % (ex, MODEL_URL)
                )
        opts = mp_vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=MODEL_FILE),
            running_mode=mp_vision.RunningMode.VIDEO,
            num_poses=1,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._pose = mp_vision.PoseLandmarker.create_from_options(opts)

    def _detect(self, rgb):
        if MP_BACKEND == "solutions":
            res = self._pose.process(rgb)
            return res.pose_landmarks.landmark if res.pose_landmarks else None
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts = int((time.time() - self._t0) * 1000)
        if ts <= self._last_ts:
            ts = self._last_ts + 1
        self._last_ts = ts
        res = self._pose.detect_for_video(img, ts)
        return res.pose_landmarks[0] if res.pose_landmarks else None

    @staticmethod
    def _draw_skeleton(frame, lms, is_moving, block_on):
        h, w = frame.shape[:2]
        # Thân trên (xanh lá, đổi sang xanh ngọc ở cẳng tay khi đang thủ)
        for a, b in SKELETON_UPPER:
            if lms[a].visibility > 0.3 and lms[b].visibility > 0.3:
                col = (255, 225, 40) if (block_on and (a, b) in ((13, 15), (14, 16))) else (0, 255, 120)
                cv2.line(
                    frame,
                    (int(lms[a].x * w), int(lms[a].y * h)),
                    (int(lms[b].x * w), int(lms[b].y * h)),
                    col,
                    4 if block_on and (a, b) in ((13, 15), (14, 16)) else 3,
                )
        # Phần chân (cam khi đang di chuyển, xanh lơ khi đứng yên)
        leg_col = (0, 165, 255) if is_moving else (230, 255, 90)
        for a, b in SKELETON_LEGS:
            if lms[a].visibility > 0.3 and lms[b].visibility > 0.3:
                cv2.line(
                    frame,
                    (int(lms[a].x * w), int(lms[a].y * h)),
                    (int(lms[b].x * w), int(lms[b].y * h)),
                    leg_col,
                    4,
                )
        for i in (0, 11, 12, 13, 14, 15, 16, 23, 24):
            if lms[i].visibility > 0.3:
                cv2.circle(frame, (int(lms[i].x * w), int(lms[i].y * h)), 5, (0, 160, 255), -1)
        for i in (25, 26, 27, 28, 29, 30, 31, 32):
            if lms[i].visibility > 0.3:
                cv2.circle(frame, (int(lms[i].x * w), int(lms[i].y * h)), 6, leg_col, -1)

    def run(self):
        cap = None
        try:
            self.status = "Đang mở camera..."
            cap = self._open_camera()
            if cap is None:
                self.error = (
                    "Không mở được camera %d. Thử --camera 1 hoặc chạy --keyboard."
                    % self.index
                )
                return
            self.status = "Đang nạp mô hình nhận diện..."
            self._make_detector()
            self.status = "Camera OK"
            while self.running:
                ok, frame = cap.read()
                if not ok:
                    time.sleep(0.01)
                    continue
                self.frames += 1
                frame = cv2.flip(frame, 1)
                rgb = np.ascontiguousarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                lms = self._detect(rgb)
                now = time.time()
                self.tracker.update(lms, now)
                if lms is not None:
                    self._draw_skeleton(frame, lms, self.tracker.is_moving, self.tracker.block_on)
                small = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
                small = np.ascontiguousarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
                with self._lock:
                    self._preview = small
        except Exception as ex:
            traceback.print_exc()
            self.error = "%s: %s" % (type(_ex := ex).__name__, ex)
        finally:
            if cap is not None:
                cap.release()

    def stop(self):
        self.running = False
