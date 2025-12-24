from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# Force WebDriverManager to use the exact ChromeDriver for your Chrome version
service = Service(ChromeDriverManager(driver_version="140.0.7339.81").install())
driver = webdriver.Chrome(service=service)

driver.get("https://jobs.nike.com")

# Example scraping
jobs = driver.find_elements(By.CSS_SELECTOR, "a.jobTitle")
for job in jobs:
    print(job.text)

driver.quit()
