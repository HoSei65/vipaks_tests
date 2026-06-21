from playwright.sync_api import Page


def test_product_power_consumption(page: Page):
    # Шаг 1: Открыть главную страницу
    page.set_viewport_size({"width": 1920, "height": 1080})
    page.goto("https://vipaks.com/")

    # Шаг 2: Перейти в раздел «Каталог» — ищем меню в шапке
    # Используем get_by_role с точным текстом, чтобы взять только ссылку в навигации
    catalog_link = page.get_by_role("navigation").get_by_role("link", name="Каталог")
    catalog_link.click()

    # Шаг 3: Выбрать раздел «Сетевые коммутаторы»
    # Ждём появления подменю и кликаем
    switch_link = page.get_by_role("link", name="Сетевые коммутаторы").first
    switch_link.click()

    # Шаг 4: Найти товар с названием «Коммутатор 1010P8 V2 АйТек ПРО» и открыть его карточку
    # Используем точное совпадение текста
    product_title = page.get_by_text("Коммутатор 1010P8 V2 АйТек ПРО", exact=True)
    product_title.click()

    # Шаг 5: Перейти на вкладку «Характеристики»
    # Вкладка "Характеристики" реализована как ссылка, а не как tab-элемент
    specs_tab = page.get_by_role("link", name="Характеристики")
    specs_tab.click()

    # Шаг 6: Найти параметр «Потребляемая мощность»
    # Ждём, пока таблица загрузится
    page.wait_for_selector("table", timeout=3000)

    # Находим ячейку с названием параметра
    label_cell = page.get_by_role("cell", name="Потребляемая мощность:")
    label_cell.scroll_into_view_if_needed()

    # Берём значение из следующей ячейки (соседней справа)
    power_value_cell = label_cell.locator("xpath=following-sibling::td")
    power_value = power_value_cell.text_content().strip()

    print(f"Потребляемая мощность: {power_value}")

    assert (
        power_value == "До 125 Вт"
    ), f"Ожидалось 'До 125 Вт', получено '{power_value}'"
