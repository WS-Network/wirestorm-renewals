import sqlite3

conn = sqlite3.connect('wirestorm.sqlite')
print('Customers table schema:')
for row in conn.execute('PRAGMA table_info(customers)'):
    print(f"  {row[1]}: {row[2]}")
conn.close()
