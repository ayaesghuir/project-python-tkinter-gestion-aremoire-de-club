import sqlite3

conn = sqlite3.connect("inventory.db")  # إذا عندك اسم آخر قوليلي
cur = conn.cursor()

# حذف table القديمة
cur.execute("DROP TABLE IF EXISTS items")

# إنشاء table جديدة صحيحة
cur.execute("""
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    quantity INTEGER DEFAULT 0,
    available INTEGER DEFAULT 1,
    image_path TEXT
)
""")

conn.commit()
conn.close()

print("Table items recreated successfully!")
