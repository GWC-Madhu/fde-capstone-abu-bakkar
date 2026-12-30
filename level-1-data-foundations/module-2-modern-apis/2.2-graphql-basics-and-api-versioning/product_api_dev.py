from fastapi import FastAPI,Depends,HTTPException
from pydantic import BaseModel
import uvicorn
import pandas as pd
from typing import Optional
import strawberry
from strawberry.fastapi import GraphQLRouter
from graphql_schema import schema
from database import get_products_db

columns = ['id','Name','Category','Price','Currency']

app = FastAPI()

def get_context(db=Depends(get_products_db)):
    return {"db": db}

graphql_router = GraphQLRouter(schema=schema, context_getter=get_context)

app.include_router(
    graphql_router,
    prefix='/graphql'
)



class Product(BaseModel):
    name : Optional[str] = None
    category : Optional[str] = None
    price : Optional[float] = None
    currency :  Optional[str] = None

@app.get('/products')
def get_products(db=Depends(get_products_db)):
    cur = db.execute('SELECT * FROM Products')
    data = cur.fetchall()
    return pd.DataFrame(data,columns=columns).to_dict(orient='records')

@app.get('/products/{id}')
def get_product(id, db =Depends(get_products_db)):
    cur = db.execute(f'SELECT * FROM Products WHERE id = {id}')
    data = cur.fetchall()
    if data == []:
        raise HTTPException(404,"Record ID doesn't exist")
    else:
        return pd.DataFrame(data,columns=columns).to_dict(orient='records')

@app.post('/products')
def create_product(product: Product,db=Depends(get_products_db)):
    id = 0
    try:
        cur = db.execute(f'SELECT id FROM Products order by id desc LIMIT 1')
        id = cur.fetchall()[0][0]
    finally:
        db.execute(f'INSERT INTO Products Values({id+1},"{product.name}","{product.category}",{product.price},"{product.currency}")')
    return id+1

@app.patch('/products/{id}')
def update_product(id,product: Product,db=Depends(get_products_db)):
    cur = db.execute(f'SELECT * FROM Products WHERE id = {id}')
    data = cur.fetchall()
    id, name, category, price, currency = data[0][0], data[0][1] if not product.name else product.name, data[0][2] if not product.category else product.category, data[0][3] if not product.price else product.price, data[0][4] if not product.currency else product.currency
    if data == []:
        raise HTTPException(404,"Record doesn't exist")
    db.execute(f'UPDATE Products SET name="{name}",category="{category}",price={price},currency="{currency}" WHERE id = {id}')
    return {
    "id": id,
    "name": name,
    "category": category,
    "price": price,
    "currency": currency
    }

@app.put('/products/{id}')
def overwrite_product(id,product: Product,db=Depends(get_products_db)):
    cur = db.execute(f'SELECT id FROM Products WHERE id = {id}')
    data = cur.fetchall()[0][0]
    if data == []:
        raise HTTPException(404,"Record doesn't exist")
    try:
        db.execute(f'UPDATE Products SET name="{product.name}",category="{product.category}",price="{product.price}",currency="{product.currency}" WHERE id = {id}')
    except Exception as e:
        missing_fields = []
        if not product.name:
            missing_fields.append('name')
        if not product.category:
            missing_fields.append('category')
        if not product.price:
            missing_fields.append('price')
        if not product.currency:
            missing_fields.append('currency')
        raise HTTPException(400,f'Please pass the values for the following fields: {missing_fields}\nError Message: {e}')
    return {
    "id": {id},
    "name": {product.name},
    "category": {product.category},
    "price": {product.price},
    "currency": {product.currency}
    }


@app.delete('/products/{id}')
def delete_product(id,db=Depends(get_products_db)):
    cur = db.execute(f'SELECT id FROM Products WHERE id = {id}')
    data = cur.fetchall()[0][0]
    if data == []:
        raise HTTPException(404,"Record doesn't exist")
    db.execute(f'DELETE FROM Products WHERE id = {id}')
