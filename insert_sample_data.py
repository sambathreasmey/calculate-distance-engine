import psycopg2
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://tourism_user:tourism_pass@localhost:5432/tourism_db")

def insert_sample_data():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()

    # Clear existing data
    cur.execute("DELETE FROM mapping_tbl")
    cur.execute("DELETE FROM tourism_place_tbl")
    cur.execute("DELETE FROM hotel_tbl")

    # Tourism places (Bangkok area)
    tourism_data = [
        ("Grand Palace", 13.7563, 100.5018),
        ("Wat Arun", 13.7437, 100.4925),
        ("Chatuchak Market", 13.7995, 100.5499),
        ("Lumpini Park", 13.7308, 100.5421),
    ]

    for name, lat, lon in tourism_data:
        cur.execute("""
            INSERT INTO tourism_place_tbl (name, lat, long)
            VALUES (%s, %s, %s)
        """, (name, lat, lon))

    # Hotels
    hotel_data = [
        ("The Peninsula Bangkok", 13.7214, 100.4960),
        ("Mandarin Oriental", 13.7237, 100.5100),
        ("Siam Kempinski", 13.7460, 100.5340),
        ("Pullman Bangkok", 13.7600, 100.5600),
        ("Anantara Riverside", 13.7000, 100.4800),
    ]

    for name, lat, lon in hotel_data:
        cur.execute("""
            INSERT INTO hotel_tbl (name, lat, long)
            VALUES (%s, %s, %s)
        """, (name, lat, lon))

    conn.commit()
    cur.close()
    conn.close()
    print("✅ Sample data inserted successfully!")

if __name__ == "__main__":
    insert_sample_data()
