import sqlite3

db = sqlite3.connect('products_db',timeout=5,autocommit=True)
db.execute('PRAGMA journal_mode=WAL')
db.execute('CREATE TABLE IF NOT EXISTS Products(id int PRIMARY KEY, name str, category str CHECK (category IN ("Electronics","Office Supplies")), price float, currency str)')
print('✅ Products Database Created')
print('✅ Products Table Created')
print('Press any key to continue...')
input()