import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

chrome_options = Options()
chrome_options.add_argument("--window-size=1920,1080")
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

all_books = []

try:
    driver.get("https://books.toscrape.com/")
    wait = WebDriverWait(driver, 8)

    wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod")))

    books = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
    print(f"Found {len(books)} books on the page.")

    book_links = []
    for b in books:
        try:
            link = b.find_element(By.TAG_NAME, "a").get_attribute("href")
            book_links.append(link)
        except:
            continue

    main_window = driver.current_window_handle

    for link in book_links[:5]:
        try:
            driver.execute_script(f"window.open('{link}', '_blank');")
            driver.switch_to.window(driver.window_handles[-1])
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))

            title = driver.find_element(By.TAG_NAME, "h1").text
            price = driver.find_element(By.CSS_SELECTOR, "p.price_color").text
            availability = driver.find_element(By.CSS_SELECTOR, "p.instock.availability").text.strip()

            all_books.append({
                "Title": title,
                "Price": price,
                "Availability": availability,
                "URL": link
            })

            print(f"Scraped: {title} | {price} | {availability}")

            driver.close()
            driver.switch_to.window(main_window)
            time.sleep(0.5)

        except Exception as e:
            print(f"ERROR on book: {e}")
            if len(driver.window_handles) > 1:
                driver.close()
                driver.switch_to.window(main_window)
            continue

finally:
    driver.quit()

df_test = pd.DataFrame(all_books)
print(f"\nTotal scraped: {len(df_test)}")
print(df_test)