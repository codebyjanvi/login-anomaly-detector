import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Add new columns
cursor.execute("ALTER TABLE tickets ADD COLUMN pnr TEXT")
cursor.execute("ALTER TABLE tickets ADD COLUMN train TEXT")
cursor.execute("ALTER TABLE tickets ADD COLUMN source TEXT")
cursor.execute("ALTER TABLE tickets ADD COLUMN destination TEXT")
cursor.execute("ALTER TABLE tickets ADD COLUMN date TEXT")

# Update sample data
cursor.execute("UPDATE tickets SET pnr='9876543210', train='Express', source='Bangalore', destination='Mumbai', date='2026-04-15' WHERE ticket_id='123'")

conn.commit()
conn.close()