import time
import base64
from wsgiref import headers
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

ECOURTS_SEARCH_URL = "https://kurnool.dcourts.gov.in/case-status-search-by-case-number/"

def start_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")  # comment out for visual debugging
    chrome_options.add_argument("--no-sandbox")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=chrome_options)

def get_captcha_image(driver):
    try:
        captcha_img_elem = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "img[src*='captcha']"))
        )
        png = captcha_img_elem.screenshot_as_png
        return base64.b64encode(png).decode("utf-8")
    except Exception as e:
        print(f"Could not load CAPTCHA image: {e}")
        return None

def get_captcha_image_for_session(search_page_url=ECOURTS_SEARCH_URL):
    driver = start_driver()
    driver.get(search_page_url)
    captcha_b64 = get_captcha_image(driver)
    return captcha_b64, driver

def submit_search_and_parse(driver, case_type, case_number, filing_year, captcha_text, cookies=None):
    if cookies:
        for cookie in cookies:
            driver.add_cookie(cookie)

    # Fill form fields with proper error handling
    try:
        Select(driver.find_element(By.NAME, "case_type")).select_by_visible_text(case_type)
    except Exception:
        try:
            driver.find_element(By.NAME, "case_type").send_keys(case_type)
        except:
            pass

    try:
        case_no_field = driver.find_element(By.NAME, "case_no")
        case_no_field.clear()
        case_no_field.send_keys(case_number)
    except:
        pass

    try:
        year_field = driver.find_element(By.NAME, "case_year")
        year_field.clear()
        year_field.send_keys(filing_year)
    except:
        pass

    try:
        captcha_field = driver.find_element(By.NAME, "captcha_code")
        captcha_field.clear()
        captcha_field.send_keys(captcha_text)
    except:
        try:
            driver.find_element(By.NAME, "captcha").send_keys(captcha_text)
        except:
            pass

    # Submit the form
    try:
        driver.find_element(By.ID, "searchBtn").click()
    except:
        try:
            driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        except:
            pass

    # Wait for results or error message - increased wait and multiple conditions
    try:
        WebDriverWait(driver, 20).until(
            EC.any_of(
                EC.presence_of_element_located((By.TAG_NAME, "table")),
                EC.presence_of_element_located((By.CSS_SELECTOR, ".error-message")),
                EC.presence_of_element_located((By.ID, "noResults"))  # if site uses this
            )
        )
    except TimeoutException:
        print("Timeout waiting for results or error message.")
        # Return default empty dict and current page source for debug
        return {
            "parties": "No results or timeout waiting for results",
            "filing_date": "N/A",
            "next_hearing": "N/A",
            "source_url": driver.current_url
        }, driver.page_source

    html = driver.page_source
    parsed = parse_result_html(html, driver.current_url)
    return parsed, html

def parse_result_html(html, base_url):
    soup = BeautifulSoup(html, "lxml")

    parties = "Not found"
    party_elems = soup.select("td.partyName, td.partyNameClause, .partyName")
    if party_elems:
        parties = " | ".join([p.get_text(strip=True) for p in party_elems[:6]])

    filing_date = "Not found"
    fd_elem = soup.find("td", string=lambda t: t and "Filing Date" in t)
    if fd_elem and fd_elem.find_next("td"):
        filing_date = fd_elem.find_next("td").get_text(strip=True)

    next_hearing = "Not found"
    nh_elem = soup.find("td", string=lambda t: t and "Next Hearing Date" in t)
    if nh_elem and nh_elem.find_next("td"):
        next_hearing = nh_elem.find_next("td").get_text(strip=True)

    return {
        "parties": parties,
        "filing_date": filing_date,
        "next_hearing": next_hearing,
        "source_url": base_url
    }

if __name__ == "__main__":
    captcha_b64, driver = get_captcha_image_for_session()
    print("CAPTCHA (base64):", captcha_b64)

    captcha_text = input("Enter CAPTCHA: ")

    result, _ = submit_search_and_parse(driver, "CC-CALENDAR CASE", "143", "2024", captcha_text)
    print(result)

    driver.quit()
