"""
Тестовый скрипт для проверки API.
"""
import requests
import json


def test_api():
    """Тестирование API."""
    base_url = "http://localhost:8000"
    
    print("🧪 Тестирование API сервера...")
    
    # Тест 1: Проверка статуса
    try:
        response = requests.get(f"{base_url}/api/rag/stats")
        if response.status_code == 200:
            data = response.json()
            print("✅ Статистика API:")
            print(f"   - Статус: {data.get('status', 'unknown')}")
            print(f"   - Чанков: {data.get('total_chunks', 0)}")
            print(f"   - Виды животных: {list(data.get('species_distribution', {}).keys())}")
        else:
            print(f"❌ Ошибка статистики: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        return
    
    # Тест 2: Поиск
    try:
        search_data = {"query": "кошка кашляет", "k": 3}
        response = requests.post(f"{base_url}/api/rag/search", json=search_data)
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Поиск работает:")
            print(f"   - Запрос: {search_data['query']}")
            print(f"   - Найдено чанков: {len(data.get('chunks', []))}")
            print(f"   - Источники: {data.get('sources', [])}")
            if data.get('chunks'):
                print("   - Первый результат:")
                chunk = data['chunks'][0]
                print(f"     * {chunk.get('disease', 'N/A')} ({chunk.get('species', 'N/A')})")
        else:
            print(f"❌ Ошибка поиска: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка поиска: {e}")
    
    # Тест 3: Поиск по симптомам
    try:
        symptoms_data = {"symptoms": ["кашель", "одышка"], "species": "cat", "k": 2}
        response = requests.post(f"{base_url}/api/rag/search-by-symptoms", json=symptoms_data)
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Поиск по симптомам работает:")
            print(f"   - Симптомы: {symptoms_data['symptoms']}")
            print(f"   - Вид: {symptoms_data['species']}")
            print(f"   - Найдено: {len(data.get('chunks', []))}")
        else:
            print(f"❌ Ошибка поиска по симптомам: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка поиска по симптомам: {e}")
    
    # Тест 4: Информация о болезни
    try:
        disease_data = {"disease_name": "астма", "species": "cat", "k": 2}
        response = requests.post(f"{base_url}/api/rag/disease-info", json=disease_data)
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Поиск болезни работает:")
            print(f"   - Болезнь: {disease_data['disease_name']}")
            print(f"   - Вид: {disease_data['species']}")
            print(f"   - Найдено: {len(data.get('chunks', []))}")
        else:
            print(f"❌ Ошибка поиска болезни: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка поиска болезни: {e}")
    
    print("\n🎉 Тестирование завершено!")


if __name__ == "__main__":
    test_api()
