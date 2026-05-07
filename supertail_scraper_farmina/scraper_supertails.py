import time
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

def scroll_until_no_new_products(driver):
    product_count = 0
    same_count = 0  # Counter for detecting unchanged product count
    max_iterations = 15  # Maximum number of scroll attempts
    iteration = 0
    
    while iteration < max_iterations:
        products = driver.find_elements(By.CLASS_NAME, "findify-components--cards--product__title")
        
        if products:
            driver.execute_script("arguments[0].scrollIntoView();", products[-1])  # Scroll to last product
        time.sleep(2)  # Allow time for new elements to load
        
        new_product_count = len(driver.find_elements(By.CLASS_NAME, "findify-components--cards--product__title"))
        
        if new_product_count == product_count:
            same_count += 1
        else:
            same_count = 0  # Reset counter if new products are found
        
        if same_count >= 2:  # Stop if two consecutive scrolls yield no new products
            break
        
        product_count = new_product_count
        iteration += 1
        print(f"Scroll iteration {iteration}: Found {new_product_count} products")

def scrape_supertails():
    try:
        options = Options()
        options.add_argument("--headless")  # Run in headless mode
        options.add_argument("--disable-gpu")  # Improve performance
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        url = "https://supertails.com/search?q=farmina"
        driver.get(url)
        
        print("Page loaded successfully!")
        
        # Wait for products to appear
        wait = WebDriverWait(driver, 10)
        
        try:
            print("Waiting for products to load...")
            wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "findify-components--cards--product__title")))
            print("Products found! Starting to scroll...")
            scroll_until_no_new_products(driver)  # Scroll to load all products
            print("Scrolling complete!")
        except Exception as e:
            print(f"Error during product loading/scrolling: {e}")
        
        print("Extracting product links from page...")
        # Get all product links using Selenium
        product_link_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/products/']")
        product_links = []
        for link_elem in product_link_elements:
            href = link_elem.get_attribute("href")
            if href and "/products/" in href:
                product_links.append(href)
        
        # Remove duplicates and keep order
        seen = set()
        unique_links = []
        for link in product_links:
            if link not in seen:
                unique_links.append(link)
                seen.add(link)
        
        print(f"Found {len(unique_links)} unique product links")
        
        print("Parsing products from page...")
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, "html.parser")
        
        products = []
        product_titles = soup.select(".findify-components--cards--product__title")
        
        for idx, product in enumerate(product_titles):
            try:
                title = product.get_text(strip=True)
                
                # Get product link from our extracted links list
                product_link = unique_links[idx] if idx < len(unique_links) else "N/A"
                
                original_price_element = product.find_next(class_="findify-components--cards--product--price__compare")
                original_price = original_price_element.find("span", style="text-decoration: line-through;") if original_price_element else None
                original_price = original_price.get_text(strip=True).replace("₹", "").strip() if original_price else "N/A"
                
                discount_element = product.find_next(class_="findify-product-card--sale-percentage")
                discount = discount_element.get_text(strip=True).replace("OFF", "").strip() if discount_element else "N/A"
                
                sale_price = product.find_next(class_="findify-components--cards--product--price__sale-price")
                current_price = product.find_next(class_="findify-components--cards--product--price__price")
                final_price = sale_price.get_text(strip=True).replace("₹", "").strip() if sale_price else (current_price.get_text(strip=True).replace("₹", "").strip() if current_price else "N/A")
                
                products.append({
                    "Title": title,
                    "Product Link": product_link,
                    "Original Price (MRP)": original_price,
                    "Discount (%)": discount,
                    "Current Price": final_price
                })
            except Exception as e:
                print(f"Error parsing product: {e}")
                continue
        
        driver.quit()
        
        if products:
            df = pd.DataFrame(products)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            excel_filename = f"cleaned_supertails_farmina_products_{timestamp}.xlsx"
            df.to_excel(excel_filename, index=False)
            print(f"Data saved to {excel_filename}")
            print(f"Total products scraped: {len(products)}")
        else:
            print("No products found to save.")
    
    except Exception as e:
        print(f"Error in scrape_supertails: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    scrape_supertails()