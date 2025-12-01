import random
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import names  

UK_CITIES = [
    "London", "Manchester", "Birmingham", "Liverpool", "Leeds", "Sheffield", 
    "Bristol", "Newcastle", "Nottingham", "Southampton", "Norwich", "Oxford", 
    "Cambridge", "Cardiff", "Edinburgh", "Glasgow", "Belfast", "Aberdeen",
    "Ipswich", "York", "Leicester", "Coventry", "Bath", "Portsmouth"
]

def load_emails(filename):
    """Load emails from a file, one email per line."""
    with open(filename, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def load_proxies(filename):
    """Load proxies from a file, one proxy per line."""
    with open(filename, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def setup_driver(proxy=None):
    """Set up and return a configured ChromeDriver that matches your browser version."""
    options = Options()
    
    if proxy:
        if '@' in proxy:
            parts = proxy.split('@')
            auth_parts = parts[0].split(':')
            if len(auth_parts) >= 2:
                username = auth_parts[0]
                password = auth_parts[1]
                host = parts[1]
                options.add_argument(f'--proxy-server={host}')
            else:
                options.add_argument(f'--proxy-server={proxy}')
        else:
            options.add_argument(f'--proxy-server={proxy}')
    
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36")
    
    os.makedirs("debug", exist_ok=True)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def handle_cookies(driver):
    """Accept cookies if the consent banner is present."""
    try:
        accept_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept All')]"))
        )
        driver.save_screenshot("debug/before_cookie.png")
        accept_button.click()
        time.sleep(1)
        driver.save_screenshot("debug/after_cookie.png")
        print("Accepted cookies")
        return True
    except Exception as e:
        print(f"Error handling cookies: {e}")
        return False

def register_email(driver, email, first_name, last_name, month, day, city):
    """Fill out and submit the registration form."""
    try:
        driver.get("https://register.warnerartists.net/edsheeran/")
        
        with open(f"debug/source_{email.split('@')[0]}.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        
        driver.save_screenshot(f"debug/initial_{email.split('@')[0]}.png")
        
        if "This site can't be reached" in driver.page_source:
            print("Site can't be reached - likely a proxy or connection issue")
            return False
            
        if "ERR_NO_SUPPORTED_PROXIES" in driver.page_source:
            print("Proxy not supported by the website")
            return False
        
        handle_cookies(driver)
        
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "form"))
            )
        except TimeoutException:
            print("Timeout waiting for form to appear")
            driver.save_screenshot(f"debug/timeout_{email.split('@')[0]}.png")
            return False
        
        driver.save_screenshot(f"debug/after_cookies_{email.split('@')[0]}.png")
        
        print(f"Page title: {driver.title}")
        print(f"Current URL: {driver.current_url}")
        
        print("Available form elements:")
        form_elements = driver.find_elements(By.TAG_NAME, "input")
        for elem in form_elements:
            print(f"Input element: {elem.get_attribute('name')} - {elem.get_attribute('id')} - {elem.get_attribute('type')}")
        
        print("Available select elements:")
        select_elements = driver.find_elements(By.TAG_NAME, "select")
        for elem in select_elements:
            print(f"Select element: {elem.get_attribute('name')} - {elem.get_attribute('id')}")
        
        try:
            email_field = driver.find_element(By.ID, "email")
            email_field.click()
            time.sleep(random.uniform(0.5, 1.5))
            email_field.send_keys(email)
            
            time.sleep(random.uniform(0.5, 1.0))
            
            firstname_field = driver.find_element(By.ID, "firstname")
            firstname_field.click()
            time.sleep(random.uniform(0.3, 0.8))
            firstname_field.send_keys(first_name)
            
            time.sleep(random.uniform(0.4, 0.9))
            
            lastname_field = driver.find_element(By.ID, "lastname")
            lastname_field.click()
            time.sleep(random.uniform(0.3, 0.8))
            lastname_field.send_keys(last_name)
            
            driver.save_screenshot(f"debug/after_names_{email.split('@')[0]}.png")
            
            try:
                month_button = driver.find_element(By.XPATH, "//button[text()='Month']")
                month_button.click()
                time.sleep(1)
                
                month_option = driver.find_element(By.XPATH, f"//div[contains(@class, 'dropdown')]//div[text()='{month}']")
                month_option.click()
                time.sleep(1)
                
                day_button = driver.find_element(By.XPATH, "//button[text()='Day']")
                day_button.click()
                time.sleep(1)
                
                day_option = driver.find_element(By.XPATH, f"//div[contains(@class, 'dropdown')]//div[text()='{day}']")
                day_option.click()
                
            except Exception as dropdown_error:
                print(f"Error with dropdown selection: {dropdown_error}")
                
                try:
                    print("Trying alternative dropdown selection...")
                    
                    dropdown_elements = driver.find_elements(By.CSS_SELECTOR, "select")
                    
                    if len(dropdown_elements) >= 2:
                        month_select = Select(dropdown_elements[0])
                        month_select.select_by_visible_text(month)
                        
                        time.sleep(0.5)
                        
                        day_select = Select(dropdown_elements[1])
                        day_select.select_by_visible_text(str(day))
                    else:
                        try:
                            buttons = driver.find_elements(By.CSS_SELECTOR, "button, .dropdown")
                            for button in buttons:
                                if "Month" in button.text or "Day" in button.text:
                                    print(f"Found potential dropdown: {button.text}")
                                    button.click()
                                    time.sleep(0.5)
                        except:
                            print("Could not interact with dropdown triggers")
                except Exception as alt_error:
                    print(f"Alternative dropdown selection failed: {alt_error}")
            
            driver.save_screenshot(f"debug/after_dropdowns_{email.split('@')[0]}.png")
            
            time.sleep(random.uniform(0.5, 1.0))
            
            city_field = driver.find_element(By.ID, "city")
            city_field.click()
            time.sleep(random.uniform(0.3, 0.8))
            city_field.send_keys(city)
            
            required_checkbox = driver.find_element(By.ID, "Sweeps_TermsConfirm")
            if not required_checkbox.is_selected():
                required_checkbox.click()
            
            time.sleep(random.uniform(1.0, 2.0))
            
            driver.save_screenshot(f"debug/before_submit_{email.split('@')[0]}.png")
            
            register_button = driver.find_element(By.ID, "submitbutton")
            register_button.click()
            
            time.sleep(1)
            driver.save_screenshot(f"debug/after_submit_{email.split('@')[0]}.png")
            
            print(f"Successfully registered {email}")
            return True
                
        except Exception as inner_e:
            print(f"Error while filling form: {str(inner_e)}")
            driver.save_screenshot(f"debug/error_{email.split('@')[0]}.png")
            return False
        
    except TimeoutException:
        print(f"Timeout while registering {email}")
        return False
    except Exception as e:
        print(f"Error registering {email}: {str(e)}")
        return False

def main():
    try:
        emails = load_emails("emails.txt")
    except FileNotFoundError:
        print("emails.txt file not found. Creating empty file.")
        with open("emails.txt", "w") as f:
            f.write("example@example.com\n")  
        emails = ["example@example.com"]
    
    try:
        proxies = load_proxies("proxies.txt")
    except FileNotFoundError:
        print("proxies.txt file not found. Creating empty file.")
        with open("proxies.txt", "w") as f:
            f.write("")
        print("Please add proxies to proxies.txt file.")
        proxies = []
    
    if not emails:
        print("No emails found. Please check your emails.txt file.")
        return
    
    print("Starting registration process...")
    print(f"Found {len(emails)} emails and {len(proxies)} proxies")
    
    use_proxy = len(proxies) > 0
    proxy_index = 0
    
    for email in emails:
        proxy = None
        if use_proxy:
            proxy = proxies[proxy_index % len(proxies)]
            proxy_index += 1
            print(f"Using proxy: {proxy}")
        else:
            print("Running without proxy")
        
        first_name = names.get_first_name()
        last_name = names.get_last_name()
        month = random.choice(["January", "February", "March", "April", "May", "June", 
                              "July", "August", "September", "October", "November", "December"])
        day = random.randint(1, 28)
        city = random.choice(UK_CITIES)
        
        print(f"Registering {email} as {first_name} {last_name} from {city}")
        
        driver = None
        try:
            driver = setup_driver(proxy)
            
            success = register_email(driver, email, first_name, last_name, month, day, city)
            
            if not success and use_proxy:
                print("Retrying without proxy...")
                driver.quit()
                driver = setup_driver(None)
                register_email(driver, email, first_name, last_name, month, day, city)
            
            time.sleep(random.uniform(2, 6))
            
        except Exception as e:
            print(f"Error with driver: {str(e)}")
        
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass
        
        if use_proxy:
            next_proxy = proxies[proxy_index % len(proxies)]
            print(f"Changed proxy to: {next_proxy}")

if __name__ == "__main__":
    main()
