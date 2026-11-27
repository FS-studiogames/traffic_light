import tkinter as tk
import traffic_functions as student

FONT = "Segoe UI"
BACKGROUND = "#eef2f7"
CARD = "#ffffff"
BORDER = "#dbe2ea"
HEADER = "#1e293b"
TEXT = "#1f2937"
MUTED = "#6b7280"
ERROR = "#dc2626"
SUCCESS = "#059669"

LAMPS = {"red": (24, "#ef4444", "#4b1515"), "yellow": (52, "#f59e0b", "#4a3305"), "green": (80, "#22c55e", "#0f3a1e")}
FUNCTIONS = ["next_light", "wait_time", "car_speed", "can_cross"]

CANVAS_WIDTH, CANVAS_HEIGHT = 760, 240
ROAD_TOP, ROAD_BOTTOM = 110, 190
STOP_LINE = 410
CROSSING_LEFT, CROSSING_RIGHT = 440, 500
PEDESTRIAN_X = 470
SIDEWALK_TOP, SIDEWALK_BOTTOM = 108, 222
CAR_WIDTH, CAR_TOP = 80, 158

FRAME_MS = 30
MAX_SPEED = 8
SMOOTHING = 0.1
PIXELS_PER_SPEED = 0.6
SLOW_ZONE = 90
WALK_STEP = 2
WARNING_SECONDS = 2.5


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_seconds(value):
    return is_number(value) and value > 0


def is_color(value):
    return isinstance(value, str) and value in LAMPS


def is_boolean(value):
    return isinstance(value, bool)


class TrafficApp:
    def __init__(self, root):
        self.root = root
        self.color = "red"
        self.time_left = None
        self.speed = 0
        self.car_x = -CAR_WIDTH
        self.pedestrian_y = SIDEWALK_TOP
        self.direction = 1
        self.walking = False
        self.allowed = False
        self.warning = ""
        self.warning_time = 0
        self.status = {name: ("✏️ returns nothing yet", MUTED) for name in FUNCTIONS}
        self.info = {}
        self.function_labels = {}
        root.title("Traffic Light Simulator")
        root.configure(bg=BACKGROUND)
        root.resizable(False, False)
        self.build_header()
        self.build_scene()
        self.build_info()
        self.build_function_cards()
        self.build_footer()
        self.tick()

    def make_panel(self, parent):
        return tk.Frame(parent, bg=CARD, padx=12, pady=8, highlightthickness=1, highlightbackground=BORDER)

    def build_header(self):
        header = tk.Frame(self.root, bg=HEADER, padx=24, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="🚦 Traffic Light Simulator", font=(FONT, 18, "bold"), fg="white", bg=HEADER).pack(side="left")
        tk.Label(header, text="Your functions control the crossroad", font=(FONT, 10), fg="#cbd5e1", bg=HEADER).pack(side="right")

    def build_scene(self):
        self.canvas = tk.Canvas(self.root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg="#cfe3c2", highlightthickness=0)
        self.canvas.pack(padx=20, pady=(16, 8))
        self.draw_road()
        self.draw_traffic_light()
        self.draw_car()
        self.draw_pedestrian()

    def draw_road(self):
        draw = self.canvas
        draw.create_rectangle(0, ROAD_TOP - 14, CANVAS_WIDTH, ROAD_TOP, fill="#cbd5e1", width=0)
        draw.create_rectangle(0, ROAD_BOTTOM, CANVAS_WIDTH, ROAD_BOTTOM + 14, fill="#cbd5e1", width=0)
        draw.create_rectangle(0, ROAD_TOP, CANVAS_WIDTH, ROAD_BOTTOM, fill="#475569", width=0)
        for x in range(10, CANVAS_WIDTH, 80):
            if not CROSSING_LEFT - 40 < x < CROSSING_RIGHT:
                draw.create_rectangle(x, 148, x + 40, 152, fill="#f8fafc", width=0)
        draw.create_rectangle(STOP_LINE, 152, STOP_LINE + 5, ROAD_BOTTOM, fill="#f8fafc", width=0)
        for y in range(ROAD_TOP + 4, ROAD_BOTTOM, 16):
            draw.create_rectangle(CROSSING_LEFT, y, CROSSING_RIGHT, y + 8, fill="#f8fafc", width=0)

    def draw_traffic_light(self):
        self.canvas.create_rectangle(378, 92, 384, ROAD_TOP, fill="#334155", width=0)
        self.canvas.create_rectangle(364, 8, 398, 96, fill="#111827", width=0)
        self.lamps = {color: self.canvas.create_oval(370, y - 11, 392, y + 11, width=0) for color, (y, on, off) in LAMPS.items()}
        self.draw_lamps()

    def draw_lamps(self):
        for color, (y, on, off) in LAMPS.items():
            self.canvas.itemconfig(self.lamps[color], fill=on if color == self.color else off)

    def draw_car(self):
        x, y = self.car_x, CAR_TOP
        self.canvas.create_rectangle(x, y, x + CAR_WIDTH, y + 24, fill="#ef6c3a", width=0, tags="car")
        self.canvas.create_rectangle(x + 14, y - 10, x + 62, y + 2, fill="#ef6c3a", width=0, tags="car")
        self.canvas.create_rectangle(x + 18, y - 7, x + 36, y, fill="#e0f2fe", width=0, tags="car")
        self.canvas.create_rectangle(x + 40, y - 7, x + 58, y, fill="#e0f2fe", width=0, tags="car")
        self.canvas.create_oval(x + 10, y + 16, x + 24, y + 30, fill="#111827", width=0, tags="car")
        self.canvas.create_oval(x + 56, y + 16, x + 70, y + 30, fill="#111827", width=0, tags="car")

    def draw_pedestrian(self):
        x, feet = PEDESTRIAN_X, self.pedestrian_y
        self.canvas.create_oval(x - 6, feet - 36, x + 6, feet - 24, fill="#6d28d9", width=0, tags="pedestrian")
        self.canvas.create_rectangle(x - 6, feet - 23, x + 6, feet - 9, fill="#6d28d9", width=0, tags="pedestrian")
        self.canvas.create_rectangle(x - 5, feet - 9, x - 1, feet, fill="#4c1d95", width=0, tags="pedestrian")
        self.canvas.create_rectangle(x + 1, feet - 9, x + 5, feet, fill="#4c1d95", width=0, tags="pedestrian")

    def build_info(self):
        row = tk.Frame(self.root, bg=BACKGROUND)
        row.pack(padx=14, pady=4)
        for title in ["Light", "Changes in", "Car speed", "Pedestrian"]:
            card = self.make_panel(row)
            card.configure(width=175, height=62)
            card.pack_propagate(False)
            card.pack(side="left", padx=6)
            tk.Label(card, text=title.upper(), font=(FONT, 9, "bold"), fg=MUTED, bg=CARD).pack(anchor="w")
            value = tk.Label(card, font=(FONT, 15, "bold"), fg=TEXT, bg=CARD)
            value.pack(anchor="w")
            self.info[title] = value

    def build_function_cards(self):
        row = tk.Frame(self.root, bg=BACKGROUND)
        row.pack(padx=14, pady=4)
        for name in FUNCTIONS:
            card = self.make_panel(row)
            card.configure(width=175, height=62)
            card.pack_propagate(False)
            card.pack(side="left", padx=6)
            tk.Label(card, text=f"{name}()", font=("Consolas", 11, "bold"), fg=TEXT, bg=CARD).pack(anchor="w")
            label = tk.Label(card, font=(FONT, 9), bg=CARD, wraplength=150, justify="left")
            label.pack(anchor="w")
            self.function_labels[name] = label

    def build_footer(self):
        self.footer = tk.Label(self.root, font=(FONT, 11, "bold"), bg=BACKGROUND, wraplength=740, justify="left")
        self.footer.pack(fill="x", padx=24, pady=(6, 16))

    def call(self, function, check, *args):
        name = function.__name__
        try:
            result = function(*args)
        except Exception as error:
            self.status[name] = (f"⚠ {type(error).__name__}: {error}", ERROR)
            return None
        if result is None:
            self.status[name] = ("✏️ returns nothing yet", MUTED)
            return None
        if not check(result):
            self.status[name] = (f"⚠ returned {result!r}", ERROR)
            return None
        self.status[name] = ("✅ works", SUCCESS)
        return result

    def tick(self):
        self.update_light()
        self.update_car()
        self.update_pedestrian()
        self.check_danger()
        self.refresh_panels()
        self.root.after(FRAME_MS, self.tick)

    def update_light(self):
        if self.time_left is None:
            self.time_left = self.call(student.wait_time, is_seconds, self.color)
            return
        self.time_left -= FRAME_MS / 1000
        if self.time_left > 0:
            return
        new_color = self.call(student.next_light, is_color, self.color)
        if new_color is not None:
            self.color = new_color
            self.time_left = None
            self.draw_lamps()

    def approaching(self):
        front = self.car_x + CAR_WIDTH
        return STOP_LINE - SLOW_ZONE < front <= STOP_LINE

    def update_car(self):
        target = self.call(student.car_speed, is_number, self.color, self.speed)
        if target is None:
            target = 0
        elif not self.approaching():
            target = MAX_SPEED
        self.speed += (target - self.speed) * SMOOTHING
        front_before = self.car_x + CAR_WIDTH
        self.move_car(self.speed * PIXELS_PER_SPEED)
        if self.color == "red" and front_before <= STOP_LINE < self.car_x + CAR_WIDTH:
            self.warn("⚠ The car drove through a red light! Check car_speed().")
        if self.car_x > CANVAS_WIDTH:
            self.move_car(-CAR_WIDTH - 20 - self.car_x)

    def move_car(self, step):
        self.car_x += step
        self.canvas.move("car", step, 0)

    def update_pedestrian(self):
        self.allowed = self.call(student.can_cross, is_boolean, self.color) is True
        if self.allowed:
            self.walking = True
        if not self.walking:
            return
        step = WALK_STEP * self.direction
        self.pedestrian_y += step
        self.canvas.move("pedestrian", 0, step)
        if self.pedestrian_y >= SIDEWALK_BOTTOM or self.pedestrian_y <= SIDEWALK_TOP:
            self.walking = False
            self.direction *= -1

    def check_danger(self):
        on_road = ROAD_TOP < self.pedestrian_y < ROAD_BOTTOM + 30
        car_on_crossing = self.car_x + CAR_WIDTH > CROSSING_LEFT and self.car_x < CROSSING_RIGHT
        if on_road and car_on_crossing:
            self.warn("⚠ Danger! The car is on the crossing while someone is walking. Check can_cross().")

    def warn(self, text):
        self.warning = text
        self.warning_time = WARNING_SECONDS

    def refresh_panels(self):
        self.info["Light"].configure(text=self.color.capitalize(), fg=LAMPS[self.color][1])
        self.info["Changes in"].configure(text="never" if self.time_left is None else f"{max(self.time_left, 0):.1f} s")
        self.info["Car speed"].configure(text=f"{self.speed:.1f}")
        self.info["Pedestrian"].configure(text="Walking" if self.walking else "Walk" if self.allowed else "Wait")
        for name, (text, color) in self.status.items():
            self.function_labels[name].configure(text=text, fg=color)
        self.refresh_footer()

    def refresh_footer(self):
        self.warning_time -= FRAME_MS / 1000
        done = sum(1 for text, color in self.status.values() if color == SUCCESS)
        if self.warning_time > 0:
            self.footer.configure(text=self.warning, fg=ERROR)
        elif done == len(FUNCTIONS):
            self.footer.configure(text="🎉 All 4 functions work! The crossroad is safe.", fg=SUCCESS)
        else:
            self.footer.configure(text=f"{done} of 4 functions working. Keep going!", fg=MUTED)


if __name__ == "__main__":
    window = tk.Tk()
    TrafficApp(window)
    window.mainloop()
