from fastapi import FastAPI, Query
from typing import Optional

my_application = FastAPI()

# Ваши данные
sample_product_1 = {
    "product_id": 123,
    "name": "Smartphone",
    "category": "Electronics",
    "price": 599.99
}

sample_product_2 = {
    "product_id": 456,
    "name": "Phone Case",
    "category": "Accessories",
    "price": 19.99
}

sample_product_3 = {
    "product_id": 789,
    "name": "Iphone",
    "category": "Electronics",
    "price": 1299.99
}

sample_product_4 = {
    "product_id": 101,
    "name": "Headphones",
    "category": "Accessories",
    "price": 99.99
}

sample_product_5 = {
    "product_id": 202,
    "name": "Smartwatch",
    "category": "Electronics",
    "price": 299.99
}

sample_products = [sample_product_1, sample_product_2, sample_product_3, sample_product_4, sample_product_5]

# Эндпоинт 1: получить продукт по ID
@my_application.get('/product/{product_id}')
async def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    return {"error": "Product not found"}

# Эндпоинт 2: поиск продуктов
@my_application.get('/products/search')
async def search_products(
    keyword: str,
    category: Optional[str] = None,
    limit: int = 10
):
    result = []
    for product in sample_products:
        # Проверяем, есть ли keyword в названии
        if keyword.lower() in product["name"].lower():
            # Проверяем категорию (если указана)
            if category is None or product["category"].lower() == category.lower():
                result.append(product)
    
    # Возвращаем только первые limit продуктов
    return result[:limit]