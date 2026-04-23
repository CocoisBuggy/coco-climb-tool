import sqlite3
from typing import List, Dict, Tuple

DB_PATH = "/home/coco/Git/coco-climb-tool/data/climb_data.sqlite"


def init_db():
    """Initializes the database with schema if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS areas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS climbs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            grade TEXT,
            area_id INTEGER,
            FOREIGN KEY (area_id) REFERENCES areas (id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS boulders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            grade TEXT,
            area_id INTEGER,
            FOREIGN KEY (area_id) REFERENCES areas (id)
        )
    """
    )

    conn.commit()
    conn.close()


def get_local_areas() -> List[Tuple[int, str]]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM areas")
    areas = cursor.fetchall()
    conn.close()
    return areas


def get_items_for_area(area_id: int) -> List[Dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    items = []

    # Fetch climbs
    cursor.execute(
        "SELECT name, description, grade FROM climbs WHERE area_id = ?", (area_id,)
    )
    for row in cursor.fetchall():
        item = dict(row)
        item["type"] = "climb"
        items.append(item)

    # Fetch boulders
    cursor.execute(
        "SELECT name, description, grade FROM boulders WHERE area_id = ?", (area_id,)
    )
    for row in cursor.fetchall():
        item = dict(row)
        item["type"] = "climb"  # Mapping to 'climb' type for the GQL mutation
        item["is_boulder"] = True
        items.append(item)

    conn.close()
    return items
