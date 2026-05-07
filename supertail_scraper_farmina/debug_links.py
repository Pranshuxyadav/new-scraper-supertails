import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
url = "https://supertails.com/search?q=farmina"
driver.get(url)

print("Page loaded successfully!")

wait = WebDriverWait(driver, 10)
wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "findify-components--cards--product__title")))

# Scroll a bit
products = driver.find_elements(By.CLASS_NAME, "findify-components--cards--product__title")
if products:
    driver.execute_script("arguments[0].scrollIntoView();", products[-1])
    time.sleep(2)

page_source = driver.page_source
soup = BeautifulSoup(page_source, "html.parser")

# Find first 3 products and print their HTML
product_titles = soup.select(".findify-components--cards--product__title")
print(f"\nFound {len(product_titles)} products")
print("\n=== First Product Link Search ===\n")

product = product_titles[0]
print(f"Title: {product.get_text(strip=True)}")
print(f"\nProduct Title Element: {product.name}")

# Look for links in various parent levels
current = product
level = 0
while current and level < 10:
    print(f"\nLevel {level} ({current.name}): class={current.get('class')}")
    link = current.find("a", recursive=False)
    if link:
        print(f"  -> Found link: {link.get('href')}")
        break
    current = current.parent
    level += 1

driver.quit()
