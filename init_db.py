from database import get_connection


def column_exists(cursor, table_name, column_name):
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    return any(column[1] == column_name for column in columns)


def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS grape_varieties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        color TEXT,
        use_type TEXT,
        frost_resistance TEXT,
        ripening_time TEXT,
        disease_resistance TEXT,
        growth_strength TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS plants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plant_code TEXT NOT NULL UNIQUE,
        variety_id INTEGER NOT NULL,
        clone_name TEXT,
        rootstock TEXT,
        planting_year INTEGER,
        location_area TEXT,
        location_row TEXT,
        location_spot TEXT,
        status TEXT,
        notes TEXT,
        location_id INTEGER,
        purchase_place TEXT,
        purchase_date TEXT,
        FOREIGN KEY (variety_id) REFERENCES grape_varieties(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS locations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        area TEXT NOT NULL,
        row_name TEXT,
        spot TEXT,
        place_type TEXT,
        notes TEXT,
        UNIQUE(area, row_name, spot)
    )
    """)

    if not column_exists(cursor, "plants", "location_id"):
        cursor.execute("ALTER TABLE plants ADD COLUMN location_id INTEGER")

    if not column_exists(cursor, "plants", "clone_name"):
        cursor.execute("ALTER TABLE plants ADD COLUMN clone_name TEXT")

    if not column_exists(cursor, "plants", "purchase_place"):
        cursor.execute("ALTER TABLE plants ADD COLUMN purchase_place TEXT")

    if not column_exists(cursor, "plants", "purchase_date"):
        cursor.execute("ALTER TABLE plants ADD COLUMN purchase_date TEXT")
        
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_database()
    print("Tietokanta alustettu/päivitetty onnistuneesti.")