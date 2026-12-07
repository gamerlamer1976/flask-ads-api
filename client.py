import requests
import time

HOST = 'http://127.0.0.1:5000/api/v1'

email1 = f"user1_{int(time.time())}@mail.com"
email2 = f"user2_{int(time.time())}@mail.com"

print("--- 1. Создание пользователя 1 (Владелец) ---")
resp = requests.post(f"{HOST}/users/", json={"email": email1, "password": "password123"})
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")
user1_id = resp.json().get("id")

print("\n--- 2. Создание пользователя 2 (Злоумышленник) ---")
resp = requests.post(f"{HOST}/users/", json={"email": email2, "password": "password123"})
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")
user2_id = resp.json().get("id")

print("\n--- 3. Создание объявления от лица пользователя 1 ---")
resp = requests.post(f"{HOST}/advertisements/",
                     json={"title": "Продам гараж", "description": "Срочно, недорого!"},
                     headers={"user-id": str(user1_id)})
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")
ad_id = resp.json().get("id")

print("\n--- 4. Получение объявления (доступно всем) ---")
resp = requests.get(f"{HOST}/advertisements/{ad_id}/")
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")

print("\n--- 5. Попытка обновить чужое объявление (пользователь 2) ---")
resp = requests.patch(f"{HOST}/advertisements/{ad_id}/",
                      json={"title": "Хакерский заголовок"},
                      headers={"user-id": str(user2_id)})
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")

print("\n--- 6. Успешное обновление своего объявления (пользователь 1) ---")
resp = requests.patch(f"{HOST}/advertisements/{ad_id}/",
                      json={"title": "Продам большой гараж"},
                      headers={"user-id": str(user1_id)})
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")

print("\n--- 7. Удаление объявления (пользователь 1) ---")
resp = requests.delete(f"{HOST}/advertisements/{ad_id}/",
                       headers={"user-id": str(user1_id)})
print(f"Статус: {resp.status_code} | Ответ: {resp.json()}")
