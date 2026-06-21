# Тестовое задание для ООО "Випакс+" на должность QA-инженер

Автотесты для сайта https://vipaks.com/

---

## Описание

Проект содержит автотесты для проверки функциональности сайта https://vipaks.com/:

Тест 1 Проверка карточки товара (потребляемая мощность)

Тест 2.1 Открытие калькулятора подбора оборудования

Тест 2.2 Проверка количества серверов (8 параметризованных кейсов)

Тест 2.3.1 Граничные значения Потока 1

Тест 2.3.2 Граничные значения Потока 2

Тест 2.4 Совместная проверка обоих потоков

---

Требования

- Python 3.10+
- Playwright
- pytest

---

Установка

1. Клонировать репозиторий

```bash
git clone https://github.com/HoSei65/vipaks_tests.git
cd vipaks_tests
```

2. Создание и активирование виртуального окружения

python -m venv .venv
source .venv/bin/activate # Linux/Mac

или

.venv\Scripts\activate # Windows

3. Установка зависимостей

pip install -r requirements.txt
playwright install chromium

4. Запуск тестов

Тесты по умолчанию в режиме -headed, это прописано в файле pytest.ini\*

Все тесты:
pytest tests/ -v

Тест 1 (карточка товара):
pytest tests/test_product_card.py -v

Тест 2.2 (параметризация, 8 кейсов):
pytest tests/test_calculator.py::test_calculator_servers_count -v

Один кейс из параметризации (например, 129 камер):
pytest tests/test_calculator.py::test_calculator_servers_count -v -k "129"
