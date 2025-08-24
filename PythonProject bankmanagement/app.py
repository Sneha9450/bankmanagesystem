from flask import Flask, render_template, request, redirect, session, flash
from db_config import get_db_connection

app = Flask(__name__)
app.secret_key = "your_secret_key"


# Home (Login Page)
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            return redirect("/dashboard")
        else:
            flash("Invalid Credentials")
    return render_template("index.html")


# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, email, password, balance) VALUES (%s, %s, %s, %s)",
                       (name, email, password, 0))
        conn.commit()
        conn.close()
        flash("Registration successful. Please login.")
        return redirect("/")
    return render_template("register.html")


# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
    user = cursor.fetchone()
    conn.close()

    return render_template("dashboard.html", user=user)


# Deposit Money
@app.route("/deposit", methods=["POST"])
def deposit():
    if "user_id" not in session:
        return redirect("/")

    amount = int(request.form["amount"])
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET balance = balance + %s WHERE id=%s", (amount, session["user_id"]))
    conn.commit()
    conn.close()
    flash("Deposit successful!")
    return redirect("/dashboard")


# Withdraw Money
@app.route("/withdraw", methods=["POST"])
def withdraw():
    if "user_id" not in session:
        return redirect("/")

    amount = int(request.form["amount"])
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT balance FROM users WHERE id=%s", (session["user_id"],))
    user = cursor.fetchone()

    if user["balance"] >= amount:
        cursor.execute("UPDATE users SET balance = balance - %s WHERE id=%s", (amount, session["user_id"]))
        conn.commit()
        flash("Withdrawal successful!")
    else:
        flash("Insufficient balance!")

    conn.close()
    return redirect("/dashboard")


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
