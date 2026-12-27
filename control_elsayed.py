"""Control Elsayed: play an Android phone from the PC (needs adb + scrcpy-server 3.3.1)."""
import json, random, socket, struct, subprocess, sys, threading, time
from pathlib import Path

import av
import pygame

APP_NAME = "Control Elsayed"
VERSION = "3.3.1"          # must match the scrcpy-server file
MAX_SIZE, FPS, BITRATE = 1280, 60, 8_000_000
PORT = 27183
HERE = Path(__file__).resolve().parent
KEYMAP = HERE / "keymap.json"
DOWN, UP, MOVE = 0, 1, 2
JOY_ID, LOOK_ID, DIRECT_ID, KEY_ID = 1, 2, 3, 100
DEFAULTS = {"joystick": [0.18, 0.72], "radius": 0.09, "look": [0.65, 0.45],
            "sensitivity": 1.0, "buttons": {}}


def load_map():
    try:
        return {**DEFAULTS, **json.loads(KEYMAP.read_text("utf-8"))}
    except (OSError, ValueError):
        return json.loads(json.dumps(DEFAULTS))


def touch_packet(action, pid, x, y, w, h):
    x = max(0, min(int(x), w - 1))
    y = max(0, min(int(y), h - 1))
    pressure = 0 if action == UP else 0xFFFF
    return struct.pack(">BBqiiHHHII", 2, action, pid, x, y, w, h, pressure, 0, 0)


class Phone:
    def __init__(self):
        local = HERE / ("adb.exe" if sys.platform == "win32" else "adb")
        self.adb = str(local) if local.exists() else "adb"
        jar = HERE / "scrcpy-server"
        if not jar.exists():
            sys.exit("ملف scrcpy-server مش موجود جنب البرنامج")
        self.run("push", str(jar), "/data/local/tmp/scrcpy-server.jar")
        scid = f"{random.randrange(1, 0x7FFFFFFF):08x}"
        self.run("forward", f"tcp:{PORT}", f"localabstract:scrcpy_{scid}")
        self.server = subprocess.Popen([
            self.adb, "shell", "CLASSPATH=/data/local/tmp/scrcpy-server.jar",
            "app_process", "/", "com.genymobile.scrcpy.Server", VERSION,
            f"scid={scid}", "tunnel_forward=true", "audio=false", "control=true",
            "clipboard_autosync=false", "send_device_meta=false",
            "send_codec_meta=false", f"max_size={MAX_SIZE}", f"max_fps={FPS}",
            f"video_bit_rate={BITRATE}"])
        self.video = self.connect_video()
        self.control = socket.create_connection(("127.0.0.1", PORT))
        self.control.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.video.settimeout(None)
        self.control.settimeout(None)
        self.frame, self.alive = None, True
        threading.Thread(target=self.decode, daemon=True).start()
        threading.Thread(target=self.drain, daemon=True).start()

    def run(self, *args):
        if subprocess.run([self.adb, *args]).returncode:
            sys.exit("adb فشل: اتأكد إن الكابل متوصل وتصحيح USB مفعل ووافقت على الرسالة")

    def connect_video(self):
        for _ in range(100):
            try:
                s = socket.create_connection(("127.0.0.1", PORT), timeout=2)
                if s.recv(1):      # dummy byte: server is ready
                    return s
                s.close()
            except OSError:
                pass
            time.sleep(0.1)
        sys.exit("معرفتش أوصل للموبايل. بص على رسالة الخطأ اللي فوق")

    def read(self, n):
        buf = bytearray()
        while len(buf) < n:
            chunk = self.video.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("الاتصال اتقطع")
            buf += chunk
        return bytes(buf)

    def decode(self):
        codec = av.CodecContext.create("h264", "r")
        codec.thread_count = 1
        codec.options = {"flags": "low_delay"}
        config = b""
        try:
            while True:
                pts, size = struct.unpack(">QI", self.read(12))
                data = self.read(size)
                if pts >> 63:               # SPS/PPS: prepend to next frame
                    config = data
                    continue
                for f in codec.decode(av.Packet(config + data)):
                    self.frame = f
                config = b""
        except Exception as e:
            print("video:", e)
            self.alive = False

    def drain(self):
        try:
            while self.control.recv(4096):
                pass
        except OSError:
            pass

    def send(self, data):
        try:
            self.control.sendall(data)
        except OSError:
            self.alive = False

    def back(self):
        for action in (DOWN, UP):
            self.send(struct.pack(">BBIII", 0, action, 4, 0, 0))

    def close(self):
        self.server.terminate()
        subprocess.run([self.adb, "forward", "--remove", f"tcp:{PORT}"])


class Controls:
    """Turns keyboard and mouse input into phone fingers."""
    WASD = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}

    def __init__(self, send, keymap):
        self.send, self.map = send, keymap
        self.size = (1280, 720)
        self.fingers = {}                  # pointer id -> (x, y)
        self.moving = set()
        self.ids = {}

    def touch(self, action, pid, x, y):
        w, h = self.size
        self.send(touch_packet(action, pid, x, y, w, h))
        if action == UP:
            self.fingers.pop(pid, None)
        else:
            self.fingers[pid] = (x, y)

    def lift(self, pid):
        if pid in self.fingers:
            self.touch(UP, pid, *self.fingers[pid])

    def release_all(self):
        for pid in list(self.fingers):
            self.lift(pid)
        self.moving.clear()

    def px(self, point):
        return point[0] * self.size[0], point[1] * self.size[1]

    def joystick(self, key, pressed):
        self.moving.add(key) if pressed else self.moving.discard(key)
        dx = sum(self.WASD[k][0] for k in self.moving)
        dy = sum(self.WASD[k][1] for k in self.moving)
        if not self.moving:
            return self.lift(JOY_ID)
        cx, cy = self.px(self.map["joystick"])
        if JOY_ID not in self.fingers:
            self.touch(DOWN, JOY_ID, cx, cy)
        r = self.map["radius"] * self.size[0]
        length = (dx * dx + dy * dy) ** 0.5 or 1
        self.touch(MOVE, JOY_ID, cx + r * dx / length, cy + r * dy / length)

    def key(self, name, pressed):
        if name in self.WASD:
            return self.joystick(name, pressed)
        if name not in self.map["buttons"]:
            return
        pid = self.ids.setdefault(name, KEY_ID + len(self.ids))
        if pressed:
            self.touch(DOWN, pid, *self.px(self.map["buttons"][name]))
        else:
            self.lift(pid)

    def look(self, dx, dy):
        w, h = self.size
        if LOOK_ID not in self.fingers:
            self.touch(DOWN, LOOK_ID, *self.px(self.map["look"]))
        x, y = self.fingers[LOOK_ID]
        s = self.map["sensitivity"]
        x, y = x + dx * s, y + dy * s
        if not (0.4 * w < x < 0.95 * w and 0.08 * h < y < 0.85 * h):
            self.lift(LOOK_ID)             # recentre the finger and carry on
            self.touch(DOWN, LOOK_ID, *self.px(self.map["look"]))
            cx, cy = self.fingers[LOOK_ID]
            x, y = cx + dx * s, cy + dy * s
        self.touch(MOVE, LOOK_ID, x, y)


def main():
    phone = Phone()
    keymap = load_map()
    ctl = Controls(phone.send, keymap)
    pygame.init()
    screen = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
    font = pygame.font.SysFont("arial", 16, bold=True)
    clock = pygame.time.Clock()
    scan = {getattr(pygame, f"KSCAN_{c.upper()}"): c for c in "abcdefghijklmnopqrstuvwxyz0123456789"}
    scan.update({pygame.KSCAN_SPACE: "space", pygame.KSCAN_LSHIFT: "shift",
                 pygame.KSCAN_LCTRL: "ctrl", pygame.KSCAN_TAB: "tab"})
    locked = edit = direct = False
    view = pygame.Rect(0, 0, 1280, 720)
    surface = last = None

    def save():
        KEYMAP.write_text(json.dumps(keymap, indent=2), "utf-8")

    def to_phone(pos):
        w, h = ctl.size
        return ((pos[0] - view.x) * w / view.w, (pos[1] - view.y) * h / view.h)

    def norm(pos):
        x, y = to_phone(pos)
        return [round(x / ctl.size[0], 4), round(y / ctl.size[1], 4)]

    def lock(value):
        nonlocal locked
        ctl.release_all()
        locked = value
        pygame.event.set_grab(value)
        pygame.mouse.set_visible(not value)
        pygame.mouse.get_rel()

    running = True
    while running and phone.alive:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.WINDOWFOCUSLOST:
                lock(False)
            elif e.type in (pygame.KEYDOWN, pygame.KEYUP):
                down = e.type == pygame.KEYDOWN
                name = scan.get(e.scancode)
                if down and e.key == pygame.K_F1:
                    edit = False
                    lock(not locked)
                elif down and e.key == pygame.K_F2:
                    lock(False)
                    edit = not edit
                elif down and e.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif down and e.key == pygame.K_ESCAPE:
                    lock(False) if locked else phone.back()
                elif edit and down:
                    pos = pygame.mouse.get_pos()
                    if e.key == pygame.K_F3:
                        keymap["joystick"] = norm(pos)
                    elif e.key == pygame.K_F4:
                        keymap["look"] = norm(pos)
                    elif e.key == pygame.K_DELETE:
                        p = norm(pos)
                        for k, v in list(keymap["buttons"].items()):
                            if abs(v[0] - p[0]) < 0.03 and abs(v[1] - p[1]) < 0.05:
                                del keymap["buttons"][k]
                    elif name and name not in ctl.WASD:
                        keymap["buttons"][name] = norm(pos)
                    save()
                elif not edit and name:
                    ctl.key(name, down)
            elif e.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                down = e.type == pygame.MOUSEBUTTONDOWN
                name = f"mouse{e.button}"
                if edit:
                    if down and e.button in (1, 2, 3):
                        keymap["buttons"][name] = norm(e.pos)
                        save()
                elif locked:
                    ctl.key(name, down)
                elif e.button == 1:
                    if down and view.collidepoint(e.pos):
                        direct = True
                        ctl.touch(DOWN, DIRECT_ID, *to_phone(e.pos))
                    elif not down:
                        direct = False
                        ctl.lift(DIRECT_ID)
            elif e.type == pygame.MOUSEMOTION:
                if locked:
                    ctl.look(*e.rel)
                elif direct and DIRECT_ID in ctl.fingers:
                    ctl.touch(MOVE, DIRECT_ID, *to_phone(e.pos))
            elif e.type == pygame.MOUSEWHEEL and locked:
                keymap["sensitivity"] = round(max(0.2, min(4, keymap["sensitivity"] + 0.1 * e.y)), 1)
                save()

        screen = pygame.display.get_surface()
        frame = phone.frame
        if frame is not None and frame is not last:
            last = frame
            if (frame.width, frame.height) != ctl.size:
                ctl.release_all()          # phone rotated
                ctl.size = (frame.width, frame.height)
            img = frame.to_ndarray(format="rgb24")
            surface = pygame.image.frombuffer(img.tobytes(), ctl.size, "RGB")
        screen.fill((0, 0, 0))
        if surface:
            view = surface.get_rect().fit(screen.get_rect())
            screen.blit(pygame.transform.smoothscale(surface, view.size), view)
        if edit:
            marks = [("WASD", keymap["joystick"]), ("LOOK", keymap["look"])]
            for label, p in marks + list(keymap["buttons"].items()):
                pos = (view.x + p[0] * view.w, view.y + p[1] * view.h)
                pygame.draw.circle(screen, (255, 200, 0), pos, 22, 3)
                text = font.render(label, True, (255, 255, 255), (0, 0, 0))
                screen.blit(text, text.get_rect(center=pos))
        pygame.display.set_caption(
            APP_NAME + " | " + ("EDIT (F2)" if edit else
            f"GAME sens {keymap['sensitivity']} (F1)" if locked else "F1 game, F2 edit"))
        pygame.display.flip()
        clock.tick(120)

    ctl.release_all()
    phone.close()
    pygame.quit()


if __name__ == "__main__":
    main()
