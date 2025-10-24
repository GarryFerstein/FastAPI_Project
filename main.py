from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID, uuid4

# Создаем экземпляр FastAPI с метаданными для документации
app = FastAPI(
    title="Супермаркет",
    description="""
    🛒  Супермаркет -  инструмент для управления вашим списком покупок.
    
    ## Возможности:
    * ✅ **Создавать** товары с детальной информацией
    * 📋 **Просматривать** весь список покупок
    * 🔍 **Находить** конкретные товары по ID
    * ✏️ **Обновлять** информацию о товарах
    * 🗑️ **Удалять** товары из списка
    * 📊 **Анализировать** расходы по категориям
    """,
    version="1.0.0",
    
    openapi_tags=[
        {
            "name": "items",
            "description": "Операции с товарами: создание, чтение, обновление, удаление товаров",
        },
        {
            "name": "analytics",
            "description": "Аналитика расходов и статистика по категориям",
        },
        {
            "name": "root",
            "description": "Основная информация и приветствие",
        }
    ]
)

# Модель для товара
class Item(BaseModel):
    id: Optional[UUID] = None
    name: str
    category: str
    price: float
    unit: str
    quantity: float
    
    class Config:
        schema_extra = {
            "example": {
                "name": "Молоко",
                "category": "Продукты",
                "price": 85.50,
                "unit": "литр",
                "quantity": 1.0
            }
        }

# Модель для ответа с расходами по категориям
class ExpensesByCategory(BaseModel):
    category: str
    total: float

# Хранилище данных (в памяти, для простоты)
items_db: List[Item] = []

# Приветственное окно
@app.get(
    "/",
    tags=["root"],
    summary="Приветствие",
    description="""
    ## Добро пожаловать в Супермаркет!
    
    Этот эндпоинт возвращает приветственное сообщение и информацию о API.
    """,
    response_description="Приветственное сообщение и ссылка на документацию"
)
async def root():
    return {"message": "Welcome to the Супермаркет! Visit /docs for API documentation."}

# Создание товара
@app.post(
    "/items/",
    response_model=Item,
    tags=["items"],
    summary="Создать новый товар",
    description="""
    ## Создание нового товара в списке покупок:
    
    Этот эндпоинт позволяет добавить новый товар с следующей информацией:
    - **name**: Название товара (обязательно)
    - **category**: Категория товара (обязательно)
    - **price**: Цена за единицу (обязательно)
    - **unit**: Единица измерения (штуки, кг, литры и т.д.)
    - **quantity**: Количество (обязательно)
    
    ## Пример тела запроса:
    ```json
    {
        "name": "Хлеб",
        "category": "Продукты",
        "price": 45.00,
        "unit": "шт",
        "quantity": 1
    }
    ```
    """,
    response_description="Созданный товар с автоматически сгенерированным ID"
)
async def create_item(item: Item):
    item.id = uuid4()
    items_db.append(item)
    return item

# Получение списка всех товаров
@app.get(
    "/items/",
    response_model=List[Item],
    tags=["items"],
    summary="Получить все товары",
    description="""
    ## Получение полного списка всех товаров:
    
    Возвращает массив всех товаров, добавленных в список покупок.
    Если товаров нет, возвращается пустой массив.
    
    ## Ответ:
    Массив объектов товаров с полной информацией.
    """,
    response_description="Список всех товаров в системе"
)
async def get_items():
    return items_db

# Получение товара по ID
@app.get(
    "/items/{item_id}",
    response_model=Item,
    tags=["items"],
    summary="Получить товар по ID",
    description="""
    ## Поиск товара по уникальному идентификатору:
    
    Возвращает информацию о конкретном товаре по его UUID.
    
    ## Параметры:
    - **item_id**: UUID товара (обязательный параметр пути)
    
    ## Ошибки:
    - **404 Not Found**: Если товар с указанным ID не найден
    """,
    response_description="Найденный товар",
    responses={
        404: {"description": "Товар не найден"}
    }
)
async def get_item(item_id: UUID):
    for item in items_db:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")

# Обновление товара
@app.put(
    "/items/{item_id}",
    response_model=Item,
    tags=["items"],
    summary="Обновить товар",
    description="""
    ## Полное обновление информации о товаре:
    
    Заменяет всю информацию о товаре на новую. 
    Требуется передать все поля, даже если они не изменились.
    
    ## Параметры:
    - **item_id**: UUID обновляемого товара (обязательный параметр пути)
    
    ## Тело запроса:
    Полная информация о товаре с обновленными данными.
    
    ## Ошибки:
    - **404 Not Found**: Если товар с указанным ID не найден
    """,
    response_description="Обновленный товар",
    responses={
        404: {"description": "Товар не найден"}
    }
)
async def update_item(item_id: UUID, item: Item):
    for i, db_item in enumerate(items_db):
        if db_item.id == item_id:
            item.id = item_id
            items_db[i] = item
            return item
    raise HTTPException(status_code=404, detail="Item not found")

# Удаление товара
@app.delete(
    "/items/{item_id}",
    tags=["items"],
    summary="Удалить товар",
    description="""
    ## Удаление товара из списка покупок:
    
    Полностью удаляет товар с указанным ID из системы.
    
    ## Параметры:
    - **item_id**: UUID удаляемого товара (обязательный параметр пути)
    
    ## Ошибки:
    - **404 Not Found**: Если товар с указанным ID не найден
    """,
    response_description="Сообщение об успешном удалении",
    responses={
        200: {"description": "Товар успешно удален"},
        404: {"description": "Товар не найден"}
    }
)
async def delete_item(item_id: UUID):
    for i, item in enumerate(items_db):
        if item.id == item_id:
            items_db.pop(i)
            return {"message": "Item deleted"}
    raise HTTPException(status_code=404, detail="Item not found")

# Получение расходов по категориям и общей суммы
@app.get(
    "/expenses/",
    tags=["analytics"],
    summary="Аналитика расходов",
    description="""
    ## Получение аналитики по расходам:
    
    Возвращает детальную информацию о расходах:
    - **by_category**: Массив расходов по каждой категории
    - **total_sum**: Общая сумма всех расходов
    
    ## Расчет:
    Для каждого товара рассчитывается: `цена × количество`
    Затем суммы группируются по категориям.
    
    ## Пример ответа:
    ```json
    {
        "by_category": [
            {"category": "Продукты", "total": 250.75},
            {"category": "Хозтовары", "total": 150.00}
        ],
        "total_sum": 400.75
    }
    ```
    """,
    response_description="Детальная аналитика расходов по категориям"
)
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