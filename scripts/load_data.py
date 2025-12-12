import psycopg2
import json
from pathlib import Path


def load_data():
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        dbname="video_analytics",
        user="postgres",
        password="2904",
    )
    cur = conn.cursor()

    # Читаем JSON
    json_path = Path(__file__).parent.parent / "data" / "videos.json"
    with open(json_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    videos = raw["videos"]
    print(f"Загружаем {len(videos)} видео...")

    # Вставляем видео
    for i, video in enumerate(videos):
        cur.execute(
            """
            INSERT INTO videos (
                id,
                creator_id,
                video_created_at,
                views_count,
                likes_count,
                comments_count,
                reports_count,
                created_at,
                updated_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (
                video["id"],
                video["creator_id"],
                video["video_created_at"],
                video.get("views_count", 0),
                video.get("likes_count", 0),
                video.get("comments_count", 0),
                video.get("reports_count", 0),
                video.get("created_at"),
                video.get("updated_at"),
            ),
        )

        if i and i % 500 == 0:
            print(f"  вставлено {i} видео...")

    # Вставляем снапшоты
    total_snapshots = 0
    for video in videos:
        snapshots = video.get("snapshots", [])
        for snapshot in snapshots:
            cur.execute(
                """
                INSERT INTO video_snapshots (
                    id,
                    video_id,
                    views_count,
                    likes_count,
                    comments_count,
                    reports_count,
                    delta_views_count,
                    delta_likes_count,
                    delta_comments_count,
                    delta_reports_count,
                    created_at,
                    updated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
                """,
                (
                    snapshot["id"],
                    snapshot["video_id"],
                    snapshot.get("views_count", 0),
                    snapshot.get("likes_count", 0),
                    snapshot.get("comments_count", 0),
                    snapshot.get("reports_count", 0),
                    snapshot.get("delta_views_count", 0),
                    snapshot.get("delta_likes_count", 0),
                    snapshot.get("delta_comments_count", 0),
                    snapshot.get("delta_reports_count", 0),
                    snapshot["created_at"],
                    snapshot.get("updated_at"),
                ),
            )
            total_snapshots += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"✅ Загружено {len(videos)} видео и {total_snapshots} снапшотов")


if __name__ == "__main__":
    load_data()
