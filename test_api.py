import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"

def test_create_item():
    print("Тест: Создание товара")
    item = {
        "name": "Молоко",
        "category": "Продовольствие",
        "price": 2.5,
        "unit": "литр",
        "quantity": 2.0
    }
    response = requests.post(f"{BASE_URL}/items/", json=item)
    assert response.status_code == 200, f"Ошибка: {response.status_code}"
    item_id = response.json()["id"]
    print(f"Товар создан: {response.json()}")
    return item_id

def test_get_items():
    print("\nТест: Получение списка товаров")
    response = requests.get(f"{BASE_URL}/items/")
    assert response.status_code == 200, f"Ошибка: {response.status_code}"
    print(f"Список товаров: {response.json()}")

def test_get_item(item_id):
    print("\nТест: Получение товара по ID")
    response = requests.get(f"{BASE_URL}/items/{item_id}")
    assert response.status_code == 200, f"Ошибка: {response.status_code}"
    print(f"Товар: {response.json()}")

def test_update_item(item_id):
    print("\nТест: Обновление товара")
    updated_item = {
        "name": "Молоко 3.2%",
        "category": "Продовольствие",
        "price": 3.0,
        "unit": "литр",
        "quantity": 1.5
    }
    response = requests.put(f"{BASE_URL}/items/{item_id}", json=updated_item)
    assert response.status_code == 200, f"Ошибка: {response.status_code}"
    print(f"Товар обновлен: {response.json()}")

def test_get_expenses():
    print("\nТест: Получение расходов по категориям")
    response = requests.get(f"{BASE_URL}/expenses/")
    assert response.status_code == 200, f"Ошибка: {response.status_code}"
    print(f"Расходы: {response.json()}")

def test_delete_item(item_id):
    print("\nТест: Удаление товара")
    response = requests.delete(f"{BASE_URL}/items/{item_id}")
    assert response.status_code == 200, f"Ошибка: {response.status_code}"
    print(f"Результат удаления: {response.json()}")

def test_get_nonexistent_item():
    print("\nТест: Получение несуществующего товара")
    fake_id = str(uuid.uuid4())
    response = requests.get(f"{BASE_URL}/items/{fake_id}")
    assert response.status_code == 404, f"Ожидалась ошибка 404, получено: {response.status_code}"
    print("Тест ошибки 404 пройден")

def run_tests():
    # Создаем первый товар
    item_id1 = test_create_item()
    
    # Создаем второй товар для проверки расходов по категориям
    item2 = {
        "name": "Телевизор",
        "category": "Электроника",
        "price": 300.0,
        "unit": "шт",
        "quantity": 1.0
    }
    response = requests.post(f"{BASE_URL}/items/", json=item2)
    item_id2 = response.json()["id"]
    
    # Тестируем все методы
    test_get_items()
    test_get_item(item_id1)
    test_update_item(item_id1)
    test_get_expenses()
    test_delete_item(item_id2)
    test_get_nonexistent_item()

if __name__ == "__main__":
    run_tests()