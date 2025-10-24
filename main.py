from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID, uuid4

app = FastAPI()

# Модель для товара
class Item(BaseModel):
    id: Optional[UUID] = None
    name: str
    category: str
    price: float
    unit: str
    quantity: float

# Модель для ответа с расходами по категориям
class ExpensesByCategory(BaseModel):
    category: str
    total: float

# Хранилище данных (в памяти, для простоты)
items_db: List[Item] = []

# Приветственное окно
@app.get("/")
async def root():
    return {"message": "Welcome to the Shopping List API! Visit /docs for API documentation."}

# Создание товара
@app.post("/items/", response_model=Item)
async def create_item(item: Item):
    item.id = uuid4()
    items_db.append(item)
    return item

# Получение списка всех товаров
@app.get("/items/", response_model=List[Item])
async def get_items():
    return items_db

# Получение товара по ID
@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: UUID):
    for item in items_db:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")

# Обновление товара
@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: UUID, item: Item):
    for i, db_item in enumerate(items_db):
        if db_item.id == item_id:
            item.id = item_id
            items_db[i] = item
            return item
    raise HTTPException(status_code=404, detail="Item not found")

# Удаление товара
@app.delete("/items/{item_id}")
async def delete_item(item_id: UUID):
    for i, item in enumerate(items_db):
        if item.id == item_id:
            items_db.pop(i)
            return {"message": "Item deleted"}
    raise HTTPException(status_code=404, detail="Item not found")

# Получение расходов по категориям и общей суммы
@app.get("/expenses/", response_model=dict)
async def get_expenses():
    expenses = {}
    total_sum = 0.0
    
    for item in items_db:
        category = item.category
        item_total = item.price * item.quantity
        if category in expenses:
            expenses[category] += item_total
        else:
            expenses[category] = item_total
        total_sum += item_total
    
    result = {
        "by_category": [
            {"category": category, "total": total}
            for category, total in expenses.items()
        ],
        "total_sum": total_sum
    }
    return result