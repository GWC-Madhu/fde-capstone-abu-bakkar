import sqlite3
from fastapi import HTTPException
class ProductsDB:
    def __init__(self):
        self.db: object
    
    def connect_products_db(self):
        self.db = sqlite3.connect('products_db',timeout=5,autocommit=True,check_same_thread=False)
        self.db.execute('PRAGMA journal_mode=WAL')
        return self.db

    def close_db(self):
        self.db.close()

def get_products_db():
    db = ProductsDB()
    try:
        yield db.connect_products_db()
    except Exception as e:
        print(e)
        raise HTTPException(500,'Failed to connect to Products Database')
    finally:
        db.close_db()