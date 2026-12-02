import tkinter as tk 
from tkinter import *
import sqlite3 
from tkinter import ttk, messagebox
import turtle
import math
#------------------------------------ Data Base ------------------------------------------------#
conn = sqlite3.connect("thailand_map_data.db")
data_Thai = conn.cursor()
TABLE_NAME = "cities"
rows = data_Thai.execute(f"SELECT name, latitude, longitude FROM {"cities"}").fetchall()
#------------------------------------ funcioun --------------------------------------------------#
if not rows : 
    raise RuntimeError (f"ไม่พบข้อมูลในตาราง")

COORDS = {}
for name, latitude, longitude in rows:
    COORDS[str(name)] = (float(latitude), float(longitude))

PROVINCES = sorted(COORDS.keys())

all_lats = [v[0] for v in COORDS.values()]
all_lons = [v[1] for v in COORDS.values()]
LAT_MIN, LAT_MAX = min(all_lats), max(all_lats)
LON_MIN, LON_MAX = min(all_lons), max(all_lons)

# --------------------------- ตัวเลือกจังหวัดแบบ Popup ---------------------------
class ProvincePicker(tk.Toplevel):
    def __init__(self, parent, title, options):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.grab_set() 
        self.selected = None
        self._full = options[:]  # เก็บลิสต์เต็มไว้สำหรับกรอง

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="ค้นหา:").grid(row=0, column=0, sticky="w")
        self.var_q = tk.StringVar()
        ent = ttk.Entry(frm, textvariable=self.var_q, width=36)
        ent.grid(row=0, column=1, sticky="we", padx=(6,0))
        ent.focus()
        ent.bind("<KeyRelease>", self._filter)

        lst_wrap = ttk.Frame(frm)
        lst_wrap.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=8)
        frm.rowconfigure(1, weight=1)
        frm.columnconfigure(1, weight=1)

        self.listbox = tk.Listbox(lst_wrap, height=16, exportselection=False)
        sb = ttk.Scrollbar(lst_wrap, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._fill(self._full)
        self.listbox.bind("<Double-Button-1>", self._ok)
        self.listbox.bind("<Return>", self._ok)

        btns = ttk.Frame(frm)
        btns.grid(row=2, column=0, columnspan=2, sticky="e")
        ttk.Button(btns, text="ยกเลิก", command=self._cancel).pack(side="right")
        ttk.Button(btns, text="ตกลง", command=self._ok).pack(side="right", padx=(0,8))

        self.protocol("WM_DELETE_WINDOW", self._cancel)

    def _fill(self, options):
        self.listbox.delete(0, tk.END)
        for o in options:
            self.listbox.insert(tk.END, o)
        if options:
            self.listbox.selection_set(0)
            self.listbox.see(0)

    def _filter(self, _=None):
        q = self.var_q.get().strip().lower()
        if not q:
            self._fill(self._full)
            return
        self._fill([o for o in self._full if q in o.lower()])

    def _ok(self, _=None):
        if self.listbox.curselection():
            idx = self.listbox.curselection()[0]
            self.selected = self.listbox.get(idx)
            self.destroy()

    def _cancel(self):
        self.selected = None
        self.destroy()

def choose_province(title):
    dlg = ProvincePicker(root, title, PROVINCES)
    root.wait_window(dlg)
    return dlg.selected

# --------------------------- คณิต Haversine (กม.) ---------------------------
def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0088  # รัศมีโลกเฉลี่ย (km)
    p = math.pi / 180.0
    dlat = (lat2 - lat1) * p
    dlon = (lon2 - lon1) * p
    a = (math.sin(dlat/2)**2
         + math.cos(lat1*p)*math.cos(lat2*p)*math.sin(dlon/2)**2)
    c = 2 * math.asin(math.sqrt(a))
    return R * c

# --------------------------- วาดด้วย turtle ---------------------------
t_screen = None
t_pen = None

def ensure_turtle():
    """รับประกันว่ามี screen/pen พร้อมใช้งาน สร้างใหม่ถ้าถูกปิดไปแล้ว"""
    global t_screen, t_pen
    try:
        if t_screen is None:
            t_screen = turtle.Screen()
            t_screen.title("เส้นทางระหว่างจังหวัด")
            t_screen.setup(900, 600)
        if t_pen is None:
            t_pen = turtle.Turtle(visible=False)
            t_pen.speed(0)
            t_pen.width(2)
    except turtle.Terminator:
        # ผู้ใช้ปิดหน้าต่างไปแล้ว -> สร้างใหม่ทั้งหมด
        t_screen = turtle.Screen()
        t_screen.title("เส้นทางระหว่างจังหวัด")
        t_screen.setup(900, 600)
        t_pen = turtle.Turtle(visible=False)
        t_pen.speed(0)
        t_pen.width(2)

def draw_path_turtle(a_name, b_name, lat1, lon1, lat2, lon2,
                     LAT_MIN, LAT_MAX, LON_MIN, LON_MAX):
    ensure_turtle()            # ให้แน่ใจว่ามีจอ/ปากกา
    t_screen.title(f"เส้นทาง: {a_name} ↔ {b_name}")

    # ฟังก์ชันแปลงพิกัด (lon, lat) -> พิกัดจอของ turtle
    W, H, MARGIN = 900, 600, 40
    def map_xy(lon, lat):
        x = MARGIN + (lon - LON_MIN) / max(1e-9, (LON_MAX - LON_MIN)) * (W - 2*MARGIN)
        y = MARGIN + (lat - LAT_MIN) / max(1e-9, (LAT_MAX - LAT_MIN)) * (H - 2*MARGIN)
        return (x - W/2, y - H/2)

    x1, y1 = map_xy(lon1, lat1)
    x2, y2 = map_xy(lon2, lat2)

    # เคลียร์เฉพาะลายเส้น (อย่าใช้ clearscreen เพราะจะทำลาย pen/screen)
    t_pen.clear()
    t_pen.penup(); t_pen.goto(x1, y1); t_pen.dot(10); t_pen.write(f"  {a_name}", font=("Arial", 10, "normal"))
    t_pen.pendown(); t_pen.goto(x2, y2)
    t_pen.penup(); t_pen.dot(10); t_pen.write(f"  {b_name}", font=("Arial", 10, "normal"))
# --------------------------- สร้าง UI หลัก ---------------------------
root = tk.Tk()
root.title("City Distance in Thailand — หน้า 4 (เลือกจังหวัดแบบตัวเลือก)")

start_var = tk.StringVar()
end_var   = tk.StringVar()

def pick_start():
    sel = choose_province("เลือกจังหวัดต้นทาง")
    if sel:
        start_var.set(sel)

def pick_end():
    sel = choose_province("เลือกจังหวัดปลายทาง")
    if sel:
        end_var.set(sel)

def compute_and_show():
    a = start_var.get().strip()
    b = end_var.get().strip()

    if not a or not b:
        messagebox.showwarning("แจ้งเตือน", "กรุณาเลือกจังหวัดต้นทางและปลายทาง")
        return
    if a == b:
        messagebox.showwarning("แจ้งเตือน", "จังหวัดต้นทางและปลายทางซ้ำกัน")
        return
    if a not in COORDS or b not in COORDS:
        messagebox.showerror("Error", "ไม่พบพิกัดจังหวัดที่เลือก")
        return

    lat1, lon1 = COORDS[a]
    lat2, lon2 = COORDS[b]
    dist_km = haversine_km(lat1, lon1, lat2, lon2)
    result_lbl.config(text=f"ระยะทาง {a} ↔ {b} ≈ {dist_km:,.2f} กม.")

    # วาดบน turtle
    draw_path_turtle(a, b, lat1, lon1, lat2, lon2,LAT_MIN, LAT_MAX, LON_MIN, LON_MAX)

pad = {"padx":12, "pady":8}
frm = ttk.Frame(root, padding=16)
frm.pack(fill="both", expand=True)

ttk.Label(frm, text="จังหวัดต้นทาง").grid(row=0, column=0, sticky="w", **pad)
row0 = ttk.Frame(frm); row0.grid(row=0, column=1, sticky="we", **pad)
ttk.Label(row0, textvariable=start_var, width=28, relief="groove", anchor="w").pack(side="left", padx=(0,6))
ttk.Button(row0, text="เลือกจังหวัด…", command=pick_start).pack(side="left")

ttk.Label(frm, text="จังหวัดปลายทาง").grid(row=1, column=0, sticky="w", **pad)
row1 = ttk.Frame(frm); row1.grid(row=1, column=1, sticky="we", **pad)
ttk.Label(row1, textvariable=end_var, width=28, relief="groove", anchor="w").pack(side="left", padx=(0,6))
ttk.Button(row1, text="เลือกจังหวัด…", command=pick_end).pack(side="left")

ttk.Button(frm, text="คำนวณระยะทางและแสดงเส้นทาง", command=compute_and_show)\
   .grid(row=2, column=0, columnspan=2, pady=14)

result_lbl = ttk.Label(frm, text="", font=("Segoe UI", 10))
result_lbl.grid(row=3, column=0, columnspan=2, sticky="w", **pad)

root.mainloop()