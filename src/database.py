import sqlite3
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd


class TrafficDatabase:

    def __init__(self, db_path="data/traffic.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.create_tables()

    def connect(self):

        conn = sqlite3.connect(
            self.db_path,
            timeout=30
        )

        conn.execute("PRAGMA foreign_keys = ON")

        return conn

    def create_tables(self):

        conn = self.connect()

        try:

            with conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS analyses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        video_name TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        duration REAL,
                        video_fps REAL,
                        processing_fps REAL,
                        total_frames INTEGER,
                        total_in INTEGER,
                        total_out INTEGER,
                        total_crossings INTEGER,
                        line_position REAL,
                        confidence REAL
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        analysis_id INTEGER NOT NULL,
                        timestamp REAL,
                        track_id INTEGER,
                        object_type TEXT,
                        direction TEXT,
                        confidence REAL,

                        FOREIGN KEY (analysis_id)
                        REFERENCES analyses(id)
                        ON DELETE CASCADE
                    )
                """)

        finally:

            conn.close()

    def save_analysis(self, metadata, events):

        conn = self.connect()

        total_in = sum(
            event["direction"] == "IN"
            for event in events
        )

        total_out = sum(
            event["direction"] == "OUT"
            for event in events
        )

        try:

            with conn:

                cursor = conn.execute("""
                    INSERT INTO analyses (
                        video_name,
                        created_at,
                        duration,
                        video_fps,
                        processing_fps,
                        total_frames,
                        total_in,
                        total_out,
                        total_crossings,
                        line_position,
                        confidence
                    )

                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    metadata["video_name"],
                    datetime.now(timezone.utc).isoformat(),
                    metadata["duration"],
                    metadata["video_fps"],
                    metadata["processing_fps"],
                    metadata["total_frames"],
                    total_in,
                    total_out,
                    total_in + total_out,
                    metadata["line_position"],
                    metadata["confidence"]
                ))

                analysis_id = cursor.lastrowid

                conn.executemany("""
                    INSERT INTO events (
                        analysis_id,
                        timestamp,
                        track_id,
                        object_type,
                        direction,
                        confidence
                    )

                    VALUES (?, ?, ?, ?, ?, ?)
                """, [
                    (
                        analysis_id,
                        event["timestamp"],
                        event["track_id"],
                        event["object_type"],
                        event["direction"],
                        event["confidence"]
                    )
                    for event in events
                ])

            return analysis_id

        finally:

            conn.close()

    def get_history(self):

        conn = self.connect()

        try:

            return pd.read_sql_query("""
                SELECT *
                FROM analyses
                ORDER BY id DESC
            """, conn)

        finally:

            conn.close()

    def get_events(self, analysis_id):

        conn = self.connect()

        try:

            return pd.read_sql_query("""
                SELECT *
                FROM events
                WHERE analysis_id = ?
                ORDER BY timestamp
            """, conn, params=(int(analysis_id),))

        finally:

            conn.close()

    def get_summary(self, analysis_id):

        conn = self.connect()

        try:

            return pd.read_sql_query("""
                SELECT
                    object_type,

                    SUM(
                        CASE WHEN direction = 'IN'
                        THEN 1 ELSE 0 END
                    ) AS total_in,

                    SUM(
                        CASE WHEN direction = 'OUT'
                        THEN 1 ELSE 0 END
                    ) AS total_out,

                    COUNT(*) AS total_crossings,

                    ROUND(
                        AVG(confidence) * 100, 2
                    ) AS avg_confidence

                FROM events

                WHERE analysis_id = ?

                GROUP BY object_type

                ORDER BY total_crossings DESC
            """, conn, params=(int(analysis_id),))

        finally:

            conn.close()

    def delete_analysis(self, analysis_id):

        conn = self.connect()

        try:

            with conn:

                conn.execute("""
                    DELETE FROM analyses
                    WHERE id = ?
                """, (int(analysis_id),))

        finally:

            conn.close()