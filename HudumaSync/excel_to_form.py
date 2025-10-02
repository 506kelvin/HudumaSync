import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import time

# Load Excel data
df = pd.read_excel("clients2.xlsx")

# Start browser
driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
driver.get("http://127.0.0.1:5000/register")  # your Flask app

for index, row in df.iterrows():
    # Fill each field
    driver.find_element(By.NAME, "id_number").clear()
    driver.find_element(By.NAME, "id_number").send_keys(str(row["ID Number"]))

    driver.find_element(By.NAME, "first_name").clear()
    driver.find_element(By.NAME, "first_name").send_keys(row["First Name"])

    driver.find_element(By.NAME, "middle_name").clear()
    driver.find_element(By.NAME, "middle_name").send_keys(row["Middle Name"])

    driver.find_element(By.NAME, "last_name").clear()
    driver.find_element(By.NAME, "last_name").send_keys(row["Last Name"])

    driver.find_element(By.NAME, "year_of_birth").clear()
    driver.find_element(By.NAME, "year_of_birth").send_keys(str(row["Year of Birth"]))

    driver.find_element(By.NAME, "service").clear()
    driver.find_element(By.NAME, "service").send_keys(row["Service"])

    # Submit
    driver.find_element(By.CSS_SELECTOR, "button").click()
    print(f"Submitted: {row['First Name']} {row['Last Name']}")

    time.sleep(2)  # wait to see the result

    # Go back to register page for next entry
    driver.get("http://127.0.0.1:5000/register")

time.sleep(3)
driver.quit()
