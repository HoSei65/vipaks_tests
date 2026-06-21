from playwright.sync_api import Page, expect
import pytest
import re


def test_calculator_opens_and_selects(page: Page):
    """Тест 2.1: Проверка открытия калькулятора через меню Поддержка"""

    # 1. Открыть главную страницу
    page.set_viewport_size({"width": 1920, "height": 1080})
    page.goto("https://vipaks.com/")

    # 2. Наводим курсор на пункт меню "Поддержка"
    support_menu = page.get_by_role("navigation").get_by_role(
        "link", name="Поддержка", exact=True
    )
    support_menu.hover(timeout=3000)

    # 3. Ожидаем раскрытие выпадющего меню
    calc_link = page.locator("text=Калькулятор подбора оборудования").first
    calc_link.wait_for(state="visible", timeout=5000)
    calc_link.click()

    # 4. Ожидание загрузки страницы калькулятора
    page.wait_for_url(
        "https://vipaks.com/support/calc/",
        timeout=10000,
    )

    # 5. Убедиться, что форма отображается, прокрутка страницы до калькулятора
    cameras_input = page.locator(".page-calculator")
    if cameras_input:
        cameras_input.scroll_into_view_if_needed()
    expect(cameras_input).to_be_visible()


def get_servers_count(page: Page) -> int:
    """Получает количество серверов из 'Всего оборудования: шт.'"""

    # Ждём появления блока "Всего оборудования:"
    page.locator("text=Всего оборудования:").wait_for(state="visible", timeout=15000)

    # Находим все элементы с "шт" и берём последний
    all_elements = page.locator("text=шт").all()
    last_element = all_elements[-1]
    servers_count_text = last_element.text_content().strip()

    # Извлекаем число
    match = re.search(r"\d+", servers_count_text)
    if match:
        return int(match.group())
    else:
        raise Exception(f"Не удалось найти число в тексте: '{servers_count_text}'")


def set_streams(
    page: Page,
    resolution: str = "Мп (1920x1080) H264",
    quality: str = "Среднее",
    fps: str = "15",
    stream2_resolution: str = None,
):
    """
    Настройка потоков для теста с параметризацией и для проверки обоих потоков, по умолчанию установлены аргументы для теста с параметризацией
    """

    print(
        f"   Настройка потоков: {resolution}, {quality}, {fps}, Поток2: {stream2_resolution or 'выключен'}"
    )

    # --- Поток 1: Разрешение ---
    resolution_trigger = page.locator("a").filter(has_text="Мп (352x288) H264")
    resolution_trigger.click()
    page.wait_for_timeout(500)

    resolution_option = page.get_by_role("listitem").filter(has_text=resolution)
    resolution_option.click()
    page.wait_for_timeout(500)
    print(f"   Разрешение Потока 1: {resolution}")

    # --- Поток 1: Качество ---
    quality_trigger = page.locator("a").filter(has_text="Низкое").first
    quality_trigger.click()
    page.wait_for_timeout(500)

    quality_option = page.get_by_role("listitem").filter(has_text=quality)
    quality_option.click()
    page.wait_for_timeout(500)
    print(f"   Качество Потока 1: {quality}")

    # --- Поток 1: Кадры/с ---
    fps_trigger = page.locator("a").filter(has_text=re.compile(r"^1$")).first
    fps_trigger.click()
    page.wait_for_timeout(500)

    fps_option = page.get_by_role("listitem").filter(has_text=re.compile(rf"^{fps}$"))
    fps_option.click()
    page.wait_for_timeout(500)
    print(f"   Кадры/с Потока 1: {fps}")

    # --- Поток 2: настройка или выключение ---
    if stream2_resolution:
        # Открываем список Потока 2
        stream2_trigger = page.locator("a").filter(has_text="Нет").nth(3)
        stream2_trigger.click()
        page.wait_for_timeout(500)

        # Выбираем разрешение Потока 2 (берём второй элемент, индекс 1)
        stream2_option = (
            page.get_by_role("listitem").filter(has_text=stream2_resolution).nth(1)
        )
        stream2_option.click()
        page.wait_for_timeout(500)
        print(f"   Разрешение Потока 2: {stream2_resolution}")

        # Качество Потока 2 (Высокое) — берём второй элемент, индекс 1
        quality2_trigger = page.locator("a").filter(has_text="Низкое")
        quality2_trigger.click()
        page.wait_for_timeout(500)

        quality2_option = page.get_by_role("listitem").filter(has_text="Высокое").nth(1)
        quality2_option.click()
        page.wait_for_timeout(500)
        print(f"   Качество Потока 2: Высокое")

        # Кадры/с Потока 2 (60) — берём второй элемент, индекс 1
        fps2_trigger = page.locator("a").filter(has_text=re.compile(r"^1$"))
        fps2_trigger.click()
        page.wait_for_timeout(500)

        fps2_option = (
            page.get_by_role("listitem").filter(has_text=re.compile(r"^60$")).nth(1)
        )
        fps2_option.click()
        page.wait_for_timeout(500)
        print(f"   Кадры/с Потока 2: 60")
    else:
        print("   Поток 2: выключен")


def get_metrics(page: Page) -> tuple:
    """
    Получает значения архива и трафика из калькулятора

    """

    # Ждём появления метрик
    page.locator("text=Объём архива требуемый для хранения всего, ГБ").wait_for(
        state="visible", timeout=10000
    )

    # --- Архив ---
    # Находим элемент с текстом
    archive_label = page.get_by_text(
        "Объём архива требуемый для хранения всего, ГБ"
    ).first

    # Ищем число в соседнем элементе (following-sibling)
    try:
        archive_value = archive_label.locator("xpath=following-sibling::*").first
        archive_text = archive_value.text_content().strip()
        print(f"   Архив (соседний): '{archive_text}'")
    except:
        # Если не работает, ищем в родительском контейнере
        parent = archive_label.locator("xpath=..")
        archive_text = parent.text_content().strip()
        print(f"   Архив (родитель): '{archive_text}'")

    # --- Трафик ---
    traffic_label = page.get_by_text(
        "Трафик, МБит/с для записи видеопотоков всех камер"
    ).first

    try:
        traffic_value = traffic_label.locator("xpath=following-sibling::*").first
        traffic_text = traffic_value.text_content().strip()
        print(f"   Трафик (соседний): '{traffic_text}'")
    except:
        parent = traffic_label.locator("xpath=..")
        traffic_text = parent.text_content().strip()
        print(f"   Трафик (родитель): '{traffic_text}'")

    # Извлекаем числа
    archive_match = re.search(r"(\d+\.?\d*)", archive_text)
    traffic_match = re.search(r"(\d+\.?\d*)", traffic_text)

    archive = float(archive_match.group(1)) if archive_match else 0.0
    traffic = float(traffic_match.group(1)) if traffic_match else 0.0

    print(f"   Архив: {archive} ГБ, Трафик: {traffic} Мбит/с")

    return archive, traffic


def set_stream2_maximum(page: Page):
    """
    Настраивает ТОЛЬКО Поток 2 на максимальные значения:
    - Разрешение: 0.9 Мп (1280x720)
    - Качество: Высокое
    - Кадры/с: 60
    """

    print("   Настройка Потока 2 (максимум)...")

    # 1. Открываем список Потока 2
    stream2_trigger = page.locator("a").filter(has_text="Нет").nth(3)
    stream2_trigger.click()
    page.wait_for_timeout(500)
    print("   Список Потока 2 открыт")

    # 2. Выбираем разрешение Потока 2 (0.9 Мп)
    stream2_option = (
        page.get_by_role("listitem").filter(has_text="Мп (1280x720) H264").nth(1)
    )
    stream2_option.click()
    page.wait_for_timeout(500)
    print(f"   Разрешение Потока 2: Мп (1280x720) H264")

    # 3. Качество Потока 2 (Высокое)
    quality2_trigger = page.locator("a").filter(has_text="Низкое").nth(1)
    quality2_trigger.click()
    page.wait_for_timeout(500)
    print("   Список качества Потока 2 открыт")

    quality2_option = page.get_by_role("listitem").filter(has_text="Высокое").nth(1)
    quality2_option.click()
    page.wait_for_timeout(500)
    print(f"   Качество Потока 2: Высокое")

    # 4. Кадры/с Потока 2 (60)
    fps2_trigger = page.locator("a").filter(has_text=re.compile(r"^1$")).nth(1)
    fps2_trigger.click()
    page.wait_for_timeout(500)
    print("   Список кадров/с Потока 2 открыт")

    fps2_option = (
        page.get_by_role("listitem").filter(has_text=re.compile(r"^60$")).nth(1)
    )
    fps2_option.click()
    page.wait_for_timeout(500)
    print(f"   Кадры/с Потока 2: 60")

    print("   Поток 2 настроен на максимум")


@pytest.mark.parametrize(
    "cameras, expected_servers",
    [(1, 1), (128, 1), (129, 2), (256, 2), (257, 3), (384, 3), (385, 4), (512, 4)],
)
def test_calculator_servers_count(page: Page, cameras: int, expected_servers: int):
    """Тест 2.2: Проверка количества серверов в рекомендациях"""

    test_calculator_opens_and_selects(page)

    # Заполняем количество камер
    cameras_field = page.get_by_role("textbox", name="1").nth(1)
    cameras_field.fill(str(cameras))
    page.wait_for_timeout(500)

    # Заполняем потоки

    set_streams(page)

    # Ждём пересчёта
    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=10000)
    except:
        pass

    # Нажимаем "Подобрать оборудование"
    submit_button = page.get_by_role("link", name="Подобрать оборудование")
    submit_button.click()

    # Ждём рекомендации
    page.locator("text=Рекомендуемые видеосерверы").wait_for(
        state="visible", timeout=10000
    )

    # Считаем количество серверов
    servers_count = get_servers_count(page)
    print(f"Для {cameras} камер: {servers_count} серверов")

    assert (
        servers_count == expected_servers
    ), f"Для {cameras} камер ожидалось {expected_servers}, получено {servers_count}"


def test_calculator_stream_boundaries(page: Page):
    """Тест 2.3.1: Граничные значения потока 1"""

    print("\n Запуск теста 2.3.1: Граничные значения потока 1")
    test_calculator_opens_and_selects(page)

    # --- Минимальные настройки ---
    print("\n Минимальные настройки:")
    set_streams(page, resolution="Мп (352x288) H264", quality="Низкое", fps="1")

    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=15000)
    except:
        pass

    archive_min, traffic_min = get_metrics(page)
    print(f" Минимум: Архив={archive_min} ГБ, Трафик={traffic_min} Мбит/с")

    # --- Максимальные настройки ---
    print("\n Максимальные настройки:")
    set_streams(page, resolution="10 Мп", quality="Высокое", fps="60")

    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=15000)
    except:
        pass

    archive_max, traffic_max = get_metrics(page)
    print(f"   Максимум: Архив={archive_max} ГБ, Трафик={traffic_max} Мбит/с")

    assert archive_max > archive_min, f"Архив: {archive_max} > {archive_min}"
    assert traffic_max > traffic_min, f"Трафик: {traffic_max} > {traffic_min}"
    print("\n Тест 2.3 пройден успешно!")


def test_calculator_stream2_boundaries(page: Page):
    """
    Тест 2.3.2: Граничные значения Потока 2
    """

    print("\n Запуск теста 2.3.2: Граничные значения Потока 2")

    # Открываем калькулятор
    test_calculator_opens_and_selects(page)

    # Устанавливаем количество камер (10)
    cameras_field = page.get_by_role("textbox", name="1").nth(1)
    cameras_field.fill("10")
    page.wait_for_timeout(500)
    print(" Количество камер: 10")

    # --- Поток 2: Минимальные настройки (выключен) ---
    print("\n Поток 2: Минимальные настройки (выключен)")
    # Поток 1: минимальные значения (0.1 Мп, Низкое, 1)
    # Поток 2: выключен (по умолчанию)
    set_streams(page, resolution="Мп (352x288) H264", quality="Низкое", fps="1")

    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=15000)
    except:
        pass

    archive_min, traffic_min = get_metrics(page)
    print(
        f"   Минимум (Поток 2 выключен): Архив={archive_min} ГБ, Трафик={traffic_min} Мбит/с"
    )

    # --- Поток 2: Максимальные настройки (0.9 Мп, Высокое, 60) ---
    print("\n Поток 2: Максимальные настройки (0.9 Мп, Высокое, 60)")
    #  Поток 1 уже настроен на минимум — не трогаем его!
    # Настраиваем ТОЛЬКО Поток 2
    set_stream2_maximum(page)

    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=15000)
    except:
        pass

    archive_max, traffic_max = get_metrics(page)
    print(
        f"   Максимум (Поток 2 включён): Архив={archive_max} ГБ, Трафик={traffic_max} Мбит/с"
    )

    # --- Проверки ---
    print("\n Проверки:")
    assert (
        archive_max > archive_min
    ), f"Архив при максимуме ({archive_max}) должен быть больше, чем при минимуме ({archive_min})"
    print(f"   Архив: {archive_max} > {archive_min}")

    assert (
        traffic_max > traffic_min
    ), f"Трафик при максимуме ({traffic_max}) должен быть больше, чем при минимуме ({traffic_min})"
    print(f"   Трафик: {traffic_max} > {traffic_min}")

    print("\n Тест 2.3.2 пройден успешно!")


def test_calculator_both_streams(page: Page):
    """
    Тест 2.4: Совместная проверка обоих потоков
    При 10 камерах сравнивает минимальные и максимальные настройки обоих потоков
    """

    print("\n Запуск теста 2.4: Совместная проверка обоих потоков")

    # Открываем калькулятор
    test_calculator_opens_and_selects(page)

    # Устанавливаем количество камер (10)
    cameras_field = page.get_by_role("textbox", name="1").nth(1)
    cameras_field.fill("10")
    page.wait_for_timeout(500)
    print(" Количество камер: 10")

    # --- Минимальные настройки обоих потоков ---
    print("\n Минимальные настройки обоих потоков:")
    set_streams(page, resolution="Мп (352x288) H264", quality="Низкое", fps="1")

    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=15000)
    except:
        pass

    archive_min, traffic_min = get_metrics(page)
    print(
        f"   Минимум (оба потока): Архив={archive_min} ГБ, Трафик={traffic_min} Мбит/с"
    )

    # --- Максимальные настройки обоих потоков ---
    print("\n Максимальные настройки обоих потоков:")

    set_streams(
        page,
        resolution="10 Мп",
        quality="Высокое",
        fps="60",
        stream2_resolution="Мп (1280x720) H264",
    )

    try:
        page.locator("text=Идёт подсчёт…").wait_for(state="hidden", timeout=15000)
    except:
        pass

    archive_max, traffic_max = get_metrics(page)
    print(
        f"   Максимум (оба потока): Архив={archive_max} ГБ, Трафик={traffic_max} Мбит/с"
    )

    # --- Проверки ---
    print("\n Проверки:")

    assert (
        archive_max > archive_min
    ), f"Архив при максимуме ({archive_max}) должен быть больше, чем при минимуме ({archive_min})"
    print(f"   Архив: {archive_max} > {archive_min}")

    assert (
        traffic_max > traffic_min
    ), f"Трафик при максимуме ({traffic_max}) должен быть больше, чем при минимуме ({traffic_min})"
    print(f"   Трафик: {traffic_max} > {traffic_min}")

    print("\n Тест 2.4 пройден успешно!")
