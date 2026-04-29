import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TEST_URL = "http://127.0.0.1:5500/dist/index.html#/"

@pytest.fixture(scope="module")
def driver():
    """Создаёт экземпляр браузера Chrome перед тестами и закрывает после."""
    options = Options()
    # options.add_argument("--headless=new")  # можно включить фоновый режим
    options.add_argument("--window-size=1380,800")
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()


def test_dishes_cards(driver):
    driver.get(TEST_URL)
    time.sleep(2)
    cards = driver.find_elements(By.CSS_SELECTOR, ".product-card")
    assert len(cards) > 0, "Карточки блюд не найдены"
    names = [
        c.find_element(By.CSS_SELECTOR, ".font-semibold").text
        for c in cards
    ]
    # проверка что карточки разные
    assert len(set(names)) > 1, "Карточки не уникальны"
    print(f"✅ Найдено карточек: {len(cards)}")

def test_dish_page_has_data(driver):
    driver.get(TEST_URL)
    wait = WebDriverWait(driver, 10)

    link = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ".product-card a[href*='#/dish/']")
        )
    )

    link.click()
    time.sleep(10)
    body_text = wait.until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    ).text.lower()

    assert "undefined" not in body_text
    assert len(body_text.strip()) > 0


def test_filters_and_sorting(driver):
    wait = WebDriverWait(driver, 10)
    driver.get(TEST_URL)
    wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".product-card")))
    filter_btn = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Фильтры') or contains(., 'Фильтр')]"))
    )
    filter_btn.click()
    dialog = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='dialog']"))
    )
    checkboxes = dialog.find_elements(By.CSS_SELECTOR, "button[role='checkbox']")
    assert len(checkboxes) > 0, "Фильтры не найдены"
    wait.until(EC.element_to_be_clickable(checkboxes[0])).click()
    apply_btn = dialog.find_element(By.XPATH, ".//button[contains(., 'Применить')]")
    apply_btn.click()
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, ".product-card")) > 0)

    cards_after_filter = driver.find_elements(By.CSS_SELECTOR, ".product-card")
    filtered_count = len(cards_after_filter)

    assert filtered_count <= 5, f"Фильтр не сработал: {filtered_count} карточек"

    # открыть сортировку
    open_sort_and_select(driver, "Цена")

    # ждём обновление DOM после сортировки
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, ".product-card")) > 0)

    cards_after_sort = driver.find_elements(By.CSS_SELECTOR, ".product-card")

    assert len(cards_after_sort) == filtered_count, \
        "Сортировка изменила количество карточек"

    print("✅ Фильтр + сортировка работают стабильно")

def test_no_rate_button(driver):
    driver.get(TEST_URL)
    time.sleep(2)

    driver.find_element(By.CSS_SELECTOR, ".product-card a").click()
    time.sleep(2)

    buttons = driver.find_elements(By.XPATH, "//*[contains(text(), 'Поставить оценку блюду')]")

    assert len(buttons) == 0, "Кнопка 'Оценить блюдо' должна отсутствовать"

    print("✅ Кнопки оценки нет")

def test_phone_input_mask(driver):
    wait = WebDriverWait(driver, 10)

    driver.get(TEST_URL)
    time.sleep(2)

    login_btn = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Войти']")
        )
    )
    login_btn.click()
    time.sleep(1)

    input_phone = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//input[@placeholder='Введите номер телефона']")
        )
    )

    input_phone.send_keys("abc1234567890xyz")
    time.sleep(1)

    value = input_phone.get_attribute("value")

    # нет букв
    assert not any(c.isalpha() for c in value), "В номере есть буквы"

    # проверка формата (примерно)
    assert len(value) > 5, "Телефон не нормализован"

    print(f"📱 Итоговый номер: {value}")



def open_sort_and_select(driver, option_text):
    wait = WebDriverWait(driver, 10)
    comboboxes = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "button[role='combobox']"))
    )
    assert len(comboboxes) >= 2, "Не найдены оба combobox"
    # ВТОРАЯ кнопка = сортировка
    sort_trigger = comboboxes[1]
    wait.until(EC.element_to_be_clickable(sort_trigger)).click()

    option = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, f"//div[@role='option' and contains(., '{option_text}')]")
        )
    )
    option.click()