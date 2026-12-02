import sqlite3

# === 1. สร้างฐานข้อมูล ===
conn = sqlite3.connect("thailand_map_data.db")
cur = conn.cursor()

# === 2. ลบตารางเก่า (ถ้ามี) ===
cur.execute("DROP TABLE IF EXISTS roads;")
cur.execute("DROP TABLE IF EXISTS cities;")

# === 3. สร้างตารางใหม่ ===
cur.execute("""
CREATE TABLE cities (
    name TEXT PRIMARY KEY,
    longitude REAL,
    latitude REAL,
    population INTEGER
);
""")

cur.execute("""
CREATE TABLE roads (
    from_city TEXT,
    to_city TEXT,
    FOREIGN KEY (from_city) REFERENCES cities(name),
    FOREIGN KEY (to_city) REFERENCES cities(name)
);
""")

# === 4. ข้อมูลจังหวัด ===
cities_data = [
    # name, longitude, latitude, population (approximate)
    ("AngThong", 100.45, 14.58, 280000),
    ("Bangkok", 100.5018, 13.7563, 5500000),
    ("BuengKan", 103.65, 18.36, 420000),
    ("BuriRam", 103.12, 14.99, 1600000),
    ("Chachoengsao", 101.07, 13.69, 720000),
    ("ChaiNat", 100.12, 15.18, 330000),
    ("Chaiyaphum", 101.95, 15.8, 1130000),
    ("Chanthaburi", 102.12, 12.61, 530000),
    ("ChiangMai", 98.98, 18.79, 1700000),
    ("ChiangRai", 99.82, 19.91, 1200000),
    ("ChonBuri", 100.99, 13.36, 1500000),
    ("Chumphon", 99.18, 10.49, 500000),
    ("Kalasin", 103.51, 16.43, 900000),
    ("KamphaengPhet", 99.52, 16.48, 720000),
    ("Kanchanaburi", 99.52, 14.02, 850000),
    ("KhonKaen", 102.83, 16.44, 1800000),
    ("Krabi", 98.89, 8.06, 460000),
    ("Lampang", 99.49, 18.29, 740000),
    ("Lamphun", 99.00, 18.58, 420000),
    ("Loei", 101.72, 17.49, 650000),
    ("LopBuri", 100.65, 14.8, 760000),
    ("MaeHongSon", 97.97, 19.3, 280000),
    ("MahaSarakham", 103.29, 16.18, 950000),
    ("Mukdahan", 104.72, 16.54, 340000),
    ("NakhonNayok", 101.21, 14.21, 270000),
    ("NakhonPathom", 100.12, 13.82, 900000),
    ("NakhonPhanom", 104.77, 17.39, 710000),
    ("NakhonRatchasima", 102.1, 14.97, 2600000),
    ("NakhonSawan", 100.12, 15.70, 1070000),
    ("NakhonSiThammarat", 99.96, 8.43, 1600000),
    ("Nan", 100.78, 18.78, 500000),
    ("Narathiwat", 101.82, 6.43, 790000),
    ("NongBuaLamPhu", 102.45, 17.2, 500000),
    ("NongKhai", 102.74, 17.88, 520000),
    ("Nonthaburi", 100.51, 13.86, 1200000),
    ("PathumThani", 100.58, 14.02, 1150000),
    ("Pattani", 101.25, 6.87, 720000),
    ("PhangNga", 98.52, 8.45, 270000),
    ("Phatthalung", 100.07, 7.62, 520000),
    ("Phayao", 99.90, 19.17, 480000),
    ("Phetchabun", 101.12, 16.42, 980000),
    ("Phetchaburi", 99.95, 13.11, 480000),
    ("Phichit", 100.35, 16.43, 540000),
    ("Phitsanulok", 100.26, 16.82, 870000),
    ("Phrae", 100.14, 18.15, 460000),
    ("Phuket", 98.39, 7.89, 420000),
    ("PrachinBuri", 101.37, 14.05, 500000),
    ("PrachuapKhiriKhan", 99.79, 11.82, 550000),
    ("Ranong", 98.63, 9.96, 190000),
    ("Ratchaburi", 99.80, 13.54, 870000),
    ("Rayong", 101.25, 12.68, 720000),
    ("RoiEt", 103.65, 16.05, 1300000),
    ("SaKaeo", 102.08, 13.81, 550000),
    ("SakonNakhon", 104.15, 17.16, 1150000),
    ("SamutPrakan", 100.62, 13.60, 1300000),
    ("SamutSakhon", 100.27, 13.53, 540000),
    ("SamutSongkhram", 100.00, 13.41, 190000),
    ("Saraburi", 100.92, 14.53, 640000),
    ("Satun", 100.06, 6.62, 320000),
    ("SingBuri", 100.40, 14.89, 220000),
    ("Sisaket", 104.33, 15.11, 1400000),
    ("Songkhla", 100.60, 7.20, 1400000),
    ("Sukhothai", 99.82, 17.00, 610000),
    ("SuphanBuri", 100.12, 14.47, 850000),
    ("SuratThani", 99.33, 9.14, 1100000),
    ("Surin", 103.49, 14.88, 1300000),
    ("Tak", 99.13, 16.88, 550000),
    ("Trang", 99.61, 7.56, 640000),
    ("Trat", 102.50, 12.24, 230000),
    ("UbonRatchathani", 104.85, 15.24, 1900000),
    ("UdonThani", 102.79, 17.41, 1600000),
    ("UthaiThani", 100.02, 15.38, 320000),
    ("Uttaradit", 100.09, 17.62, 460000),
    ("Yala", 101.28, 6.54, 530000),
    ("Yasothon", 104.14, 15.79, 530000)
]
cur.executemany("INSERT INTO cities VALUES (?,?,?,?);", cities_data)

# === 5. เส้นทาง (ตัวอย่างบางส่วน - สามารถเพิ่มได้เอง) ===
roads = [
    ("Bangkok", "Nonthaburi"),
    ("Bangkok", "PathumThani"),
    ("Bangkok", "SamutPrakan"),
    ("Bangkok", "SamutSakhon"),
    ("Bangkok", "NakhonPathom"),
    ("ChiangMai", "Lamphun"),
    ("ChiangMai", "ChiangRai"),
    ("ChiangMai", "MaeHongSon"),
    ("Lamphun", "Lampang"),
    ("Lampang", "Phrae"),
    ("Lampang", "ChiangMai"),
    ("Lampang", "Tak"),
    ("Tak", "KamphaengPhet"),
    ("Tak", "Sukhothai"),
    ("NakhonRatchasima", "Buriram"),
    ("NakhonRatchasima", "Chaiyaphum"),
    ("NakhonRatchasima", "Saraburi"),
    ("Buriram", "Surin"),
    ("Surin", "Sisaket"),
    ("Sisaket", "UbonRatchathani"),
    ("KhonKaen", "MahaSarakham"),
    ("KhonKaen", "Chaiyaphum"),
    ("KhonKaen", "Kalasin"),
    ("Kalasin", "RoiEt"),
    ("RoiEt", "Yasothon"),
    ("Yasothon", "UbonRatchathani"),
    ("UdonThani", "NongBuaLamPhu"),
    ("NongBuaLamPhu", "Loei"),
    ("Loei", "Phitsanulok"),
    ("Phitsanulok", "Sukhothai"),
    ("Phitsanulok", "Phichit"),
    ("Phichit", "NakhonSawan"),
    ("NakhonSawan", "ChaiNat"),
    ("ChaiNat", "SuphanBuri"),
    ("SuphanBuri", "NakhonPathom"),
    ("NakhonPathom", "Ratchaburi"),
    ("Ratchaburi", "Phetchaburi"),
    ("Phetchaburi", "PrachuapKhiriKhan"),
    ("PrachuapKhiriKhan", "Chumphon"),
    ("Chumphon", "SuratThani"),
    ("SuratThani", "Phatthalung"),
    ("Phatthalung", "Songkhla"),
    ("Songkhla", "Pattani"),
    ("Pattani", "Yala"),
    ("Yala", "Narathiwat")
]

# เพิ่มเส้นทางแบบไปกลับ
two_way_roads = []
for a, b in roads:
    two_way_roads.append((a, b))
    two_way_roads.append((b, a))

cur.executemany("INSERT INTO roads VALUES (?,?);", two_way_roads)

# === 6. บันทึกและปิด ===
conn.commit()
conn.close()

print("✅ Created thailand_map_data.db successfully!")
