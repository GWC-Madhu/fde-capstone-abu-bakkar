import strawberry
from strawberry.types import Info
from fastapi import HTTPException

@strawberry.type
class Products:
    id: int
    name: str
    category: str
    price: float
    currency: str

@strawberry.type
class Query:
    @strawberry.field
    def products(self, info: Info, id: int | None = None) -> list[Products]:
        db = info.context["db"]
        if id is not None:
            cur = db.execute('SELECT * FROM Products WHERE id = ?', (id,))
        else:
            cur = db.execute('SELECT * FROM Products')
        data = cur.fetchall()
        products_list = [Products(
            id=row[0],
            name=row[1],
            category=row[2],
            price=row[3],
            currency=row[4]
        ) for row in data]
        return products_list

@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_product(self, name: str, category: str, price: float, currency: str, info: Info) -> list[Products]:
        db = info.context["db"]
        cur = db.execute(f'SELECT id FROM Products order by id desc LIMIT 1')
        data = cur.fetchall()
        id = data[0][0] if data else 0
        db.execute(f'INSERT INTO Products Values({id+1},"{name}","{category}",{price},"{currency}")')
        return [Products(
            id=id+1,
            name=name,
            category=category,
            price=price,
            currency=currency
        )]

    @strawberry.mutation
    def update_product(self,info: Info, id: int,name: str | None = None,category: str | None = None,price: float | None = None,currency: str | None = None) -> list[Products]:
        # db = next(get_products_db())
        db = info.context["db"]
        cur = db.execute(f'SELECT * FROM Products WHERE id = {id}')
        data = cur.fetchall()
        if data == []:
            raise HTTPException(404, "Record doesn't exist")
        if name is None:
            name = data[0][1]
        if category is None:
            category = data[0][2]
        if price is None:
            price = data[0][3]
        if currency is None:
            currency = data[0][4]
        db.execute(f'UPDATE Products SET name="{name}",category="{category}",price={price},currency="{currency}" WHERE id = {id}')
        return [Products(
            id=id,
            name=name,
            category=category,
            price=price,
            currency=currency
        )]

schema = strawberry.Schema(query=Query, mutation=Mutation)
print(schema.as_str())