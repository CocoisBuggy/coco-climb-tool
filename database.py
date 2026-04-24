import sqlite3

DB_PATH = "/home/coco/Git/coco-climb-tool/data/climb_data.sqlite"


def get_local_areas() -> list[str]:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM area")
        return [a[0] for a in cursor.fetchall()]


def get_items_for_area(area_id: str) -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM crag WHERE area_id = ?",
            (area_id,),
        )

        crags = [dict(r) for r in cursor.fetchall()]

        for crag in crags:
            cursor.execute("SELECT * FROM climb WHERE crag_id = ?", (crag["id"],))
            crag["climbs"] = [dict(r) for r in cursor.fetchall()]

        return crags
