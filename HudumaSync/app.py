from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from datetime import date
import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="sba_system"
    )

@app.route("/")
def home():
    return redirect(url_for("register"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        id_number = request.form["id_number"]
        first_name = request.form["first_name"]
        middle_name = request.form["middle_name"]
        last_name = request.form["last_name"]
        year_of_birth = request.form["year_of_birth"]
        service = request.form["service"]

        conn = get_connection()
        cursor = conn.cursor()

        # ✅ Check if this person already exists (same ID & service)
        cursor.execute("""
            SELECT COUNT(*) FROM clients 
            WHERE id_number = %s AND service = %s AND DATE(timestamp) = CURDATE()
        """, (id_number, service))
        exists = cursor.fetchone()[0]

        if exists:
            cursor.close()
            conn.close()
            return f"Duplicate entry: ID {id_number} already registered for {service} today!"

        # ------------------------------
        # Existing logic for booking_number
        today = date.today().strftime("%Y-%m-%d")
        cursor.execute("""
            SELECT booking_number 
            FROM clients 
            WHERE service = %s AND DATE(timestamp) = %s 
            ORDER BY id DESC LIMIT 1
        """, (service, today))
        last_record = cursor.fetchone()

        if last_record:
            last_number = int(last_record[0].split("-")[-1])
            new_number = last_number + 1
        else:
            new_number = 1

        formatted_number = f"{new_number:03d}"
        booking_number = f"{service[:3].upper()}-{today}-{formatted_number}"

        cursor.execute("""
            INSERT INTO clients (id_number, first_name, middle_name, last_name, year_of_birth, service, booking_number, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
        """, (id_number, first_name, middle_name, last_name, year_of_birth, service, booking_number))
        conn.commit()
        cursor.close()
        conn.close()

        return f"Registered Successfully! Booking Number: {booking_number}"

    return render_template("register.html")

@app.route("/report")
def report():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id_number, first_name, last_name, service, booking_number, timestamp FROM clients")
    clients = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("report.html", clients=clients)

# -----------------------------
# Automation Route
# -----------------------------
@app.route("/automation", methods=["GET", "POST"])
def automation():
    message = None
    if request.method == "POST":
        # Save uploaded file
        file = request.files["excel_file"]
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        # Read Excel file
        df = pd.read_excel(filepath)

        # Start Selenium browser
        driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
        driver.get("http://127.0.0.1:5000/register")

        for index, row in df.iterrows():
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
            time.sleep(2)

            driver.get("http://127.0.0.1:5000/register")

        time.sleep(3)
        driver.quit()

        message = "Automation completed successfully!"

    return render_template("automation.html", message=message)

if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    app.run(debug=True)
