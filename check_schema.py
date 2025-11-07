import sqlite3

conn = sqlite3.connect('data/wirestorm.db')
print('Customers table schema:')
for row in conn.execute('PRAGMA table_info(customers)'):
    print(row)
conn.close()
