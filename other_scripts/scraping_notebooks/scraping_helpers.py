import time
import random
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options


def parse_price(raw_price: str):
    if not raw_price or raw_price == "N/A":
        return None, "UNKNOWN"

    currency = "UNKNOWN"
    if "€" in raw_price:
        currency = "EUR"
    elif "NOK" in raw_price:
        currency = "NOK"
    elif "$" in raw_price:
        currency = "USD"
    elif "£" in raw_price:
        currency = "GBP"
    elif "ج.م" in raw_price or "EGP" in raw_price:
        currency = "EGP"

    numeric_part = re.sub(r"[^\d]", "", raw_price)
    amount = float(numeric_part) if numeric_part else None

    return amount, currency


def get_price_robust(driver):
    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"([€£$]|ج\.م|kr)\s*[\d.,]+", body_text)
        if match:
            return match.group(0).strip()
    except:
        pass
    return "N/A"


def get_details_and_fav(driver, wait):
    rating, reviews, is_fav = "N/A", "0", 0

    try:
        try:
            review_link = wait.until(EC.presence_of_element_located(
                (By.XPATH, "//a[contains(@href, 'reviews')] | //button[contains(., 'reviews')]")
            ))
        except:
            try:
                h1_parent = driver.find_element(By.TAG_NAME, "h1").find_element(By.XPATH, "./..").text
                if "New" in h1_parent:
                    return "New", "0", 0
            except:
                pass
            return rating, reviews, is_fav

        link_text = review_link.get_attribute("textContent").strip()
        clean_link = " ".join(link_text.split())

        parent_text = review_link.find_element(By.XPATH, "./..").get_attribute("textContent").strip()
        clean_parent = " ".join(parent_text.split())

        if "Guest favorite" in clean_link or "Guest favorite" in clean_parent:
            is_fav = 1
            r_match = re.search(r"(\d\.\d{1,2})", clean_parent)
            if r_match:
                rating = r_match.group(1)
            rev_match = re.search(r"(\d+)\s*Review", clean_parent, re.IGNORECASE)
            if rev_match:
                reviews = rev_match.group(1)
        else:
            is_fav = 0
            if "New" in clean_parent:
                rating = "New"
            else:
                r_match = re.search(r"(\d\.\d{1,2})", clean_parent)
                if r_match:
                    rating = r_match.group(1)

            rev_match = re.search(r"(\d+)\s*review", clean_link, re.IGNORECASE)
            if not rev_match:
                rev_match = re.search(r"(\d+)\s*review", clean_parent, re.IGNORECASE)
            if rev_match:
                reviews = rev_match.group(1)

    except:
        pass
    return rating, reviews, is_fav


def get_property_type(driver):
    try:
        overview_el = driver.find_element(
            By.XPATH, "//h1/following::div[contains(@class,'') ][1]"
        )
        text = overview_el.text.strip()
        if text:
            return text.split("\n")[0]
    except:
        pass

    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"(Entire [A-Za-z ]+|Private room[A-Za-z ]*|Shared room[A-Za-z ]*)", body_text)
        if match:
            return match.group(1).strip()
    except:
        pass

    return "N/A"


def get_amenities_count(driver, wait):
    try:
        show_all_btn = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Show all') and contains(., 'amenities')]")
        ))
        driver.execute_script("arguments[0].click();", show_all_btn)
        time.sleep(1.0)

        amenity_items = driver.find_elements(
            By.XPATH, "//div[@role='dialog']//div[contains(@id,'listing')]//div[contains(@class,'')]"
        )
        count = len(amenity_items)

        try:
            close_btn = driver.find_element(By.XPATH, "//button[@aria-label='Close']")
            driver.execute_script("arguments[0].click();", close_btn)
        except:
            pass

        return count if count > 0 else "N/A"
    except:
        return "N/A"


def get_cleaning_fee(driver):
    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"Cleaning fee[^\d]*([\d,.]+)", body_text)
        if match:
            return match.group(1).replace(",", "")
    except:
        pass
    return "N/A"


def get_location_details(driver):
    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"(?:Where you.ll be|Location)\s*\n([^\n]+)", body_text)
        if match:
            return match.group(1).strip()
    except:
        pass
    return "N/A"


def get_availability_note(driver):
    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        match = re.search(r"(\d+)\s*nights?\s*available", body_text, re.IGNORECASE)
        if match:
            return match.group(1)
    except:
        pass
    return "N/A"