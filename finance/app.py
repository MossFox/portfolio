import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime
from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)
app.secret_key = 'goat'

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    """Show portfolio of stocks"""
    if request.method == "GET" and 'user_id' in session:
        user = session["user"][0]["username"]
        test = db.execute("SELECT Symbol, SUM(Amount) AS Amount FROM history WHERE Username = ? GROUP BY Symbol", user)
        total_cost = 0
        for stock in test:
            price = lookup(stock['Symbol'])
            stock['current_price'] = price['price']
            stock['total'] = stock['current_price'] * stock['Amount']
            total_cost += stock['total']
        try:
            balance = db.execute("SELECT cash FROM users WHERE username = ?", user)
            total_cost = total_cost + balance[0]['cash']
        except IndexError:
            return logout()
        return render_template("/index.html", test = test, balance=balance, total_cost=total_cost)
    else:
        return addcash()
def addcash():
    cash = request.form.get("addcash")
    if cash.isdigit() == False or int(cash) < 0 or float(cash) != int(cash):
        return apology("Invalid cash amount", 400)
    cash = float(cash)
    list = db.execute("SELECT cash FROM users WHERE username = ?", session["user"][0]["username"])
    balance = float(list[0]['cash'])
    newbalance = cash + balance
    db.execute("UPDATE users SET cash = ? WHERE username = ?", newbalance, session["user"][0]["username"])
    return redirect("/")


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "GET":
        return render_template("buy.html")
    if request.method == "POST":
        symbol = request.form.get("symbol")
        amount = request.form.get("shares")
        lookup_result = lookup(symbol)
        if not symbol or lookup_result == None:
            return apology("Invalid stock symbol", 400)
        if amount.isdigit() == False or int(amount) < 0 or float(amount) != int(amount):
            return apology("Invalid shares amount", 400)
        price = lookup(symbol)["price"]
        total = price * int(amount)
        current_date = datetime.now()
        user = session["user"][0]["username"]
        rows2 = db.execute("SELECT cash FROM users WHERE id = ?", session["user_id"])
        user_money = rows2[0]["cash"]
        if user_money > total:
            balance = user_money - total
            db.execute("INSERT INTO history(Username, Symbol, Amount, Date, Purchase_price, total, Transaction_type, Sell_price) VALUES (?, ?, ?, ?, ?, ?, 'Buy', '0')", user, symbol, amount, current_date, price, total)
            db.execute("UPDATE users SET cash = ? WHERE id = ?", balance, session["user_id"])
            return redirect("/")
        elif user_money < total:
            flash("Not enough funds to complete transavtion.")
        return render_template("buy.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]
        session["user"] = db.execute("SELECT username FROM users WHERE id = ?", session["user_id"])
        # Redirect user to home page
        return redirect("/quote")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "GET":
        return render_template("quote.html", symbol=None)
    if request.method == "POST":
        symbol = lookup(request.form.get("symbol"))
        if symbol == None:
            return apology("Stock doesn't exist")
        return render_template("quote.html", symbol=symbol)


@app.route("/register", methods=["GET", "POST"])
def register():

        if request.method == "POST":
            username = request.form.get("username")
            userCheck = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))
            if not username:
                return apology("Please enter a username")
            elif len(userCheck) == 1:
                return apology("Username already taken")
            # Hashes the pasword and stores it in a variable.
            password = request.form.get("password")
            confirmation = request.form.get("confirmation")
            if not password:
                return apology("Please enter a password")
            if password != confirmation:
                return apology("Passwords don't match")
            hash = generate_password_hash(password)
            db.execute("INSERT INTO users(username, hash) VALUES (?, ?)", username, hash)
            return redirect("/login")
        else:
            return render_template("register.html")

@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    if request.method == "GET":
        user = session["user"][0]["username"]
        stocks = db.execute("SELECT Symbol FROM history WHERE username = ? GROUP BY Symbol", user)
        return render_template("sell.html", stocks=stocks)
    if request.method == "POST":
        symbol = request.form.get("symbol")
        lookup_result = lookup(symbol)
        if not isinstance(lookup_result, dict) or 'symbol' not in lookup_result or 'price' not in lookup_result:
            flash("Invalid stock symbol")
            return redirect("/sell")
        amount = request.form.get("shares")
        if not amount or not amount.isnumeric() or int(amount) <= 0:
            return apology("Invalid shares amount", 400)
        amount = int(amount)
        price = lookup(symbol)["price"]
        total = price * amount
        user = session["user"][0]["username"]
        user_amount = db.execute("SELECT SUM(Amount) FROM history WHERE Username = ? AND Symbol = ?", user, symbol)
        user_amount = user_amount[0]["SUM(Amount)"]
        if user_amount < amount:
            return apology("User has less stocks", 400)
        current_date = datetime.today()
        rows2 = db.execute("SELECT cash FROM users WHERE id = ?", session["user_id"])
        user_money = rows2[0]["cash"]
        balance = user_money + total
        db.execute("INSERT INTO history(Username, Symbol, Amount, Date, Sell_price, total, Transaction_type, Purchase_price) VALUES (?, ?, ?, ?, ?, ?, 'Sell', '0')", user, symbol, amount * -1, current_date, price, total)
        db.execute("UPDATE users SET cash = ? WHERE id = ?", balance, session["user_id"])
        return redirect("/")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    if request.method == "GET":
        user = session["user"][0]["username"]
        history = db.execute("SELECT * FROM history WHERE Username = ?", user)
        return render_template("history.html", history=history)



    # to clear the users table seed use: sqlite> UPDATE SQLITE_SEQUENCE SET seq = 0 WHERE name = 'users';
    # DELETE FROM users; to clear the table
    # DELETE FROM history;
    # UPDATE SQLITE_SEQUENCE SET seq = 0 WHERE name = 'history';
    # UPDATE SQLITE_SEQUENCE SET seq = 0 WHERE name = 'users';
    # check50 cs50/problems/2024/x/finance for check
    #Transaction_id; Transaction type; Symbol; Purchace Price; Sell Price; Amount; Date/Time; total;

@app.route("/pass_change", methods=["GET", "POST"])
def pass_change():
    if request.method == "POST":
        username = request.form.get("username")
        if not username:
            return apology("must provide username", 403)
        oldpass = request.form.get("password")
        if not oldpass:
            return apology("must provide password", 403)
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))
        passcheck = check_password_hash(rows[0]["hash"], request.form.get("password"))
        if len(rows) != 1 or not passcheck:
            return apology("invalid username and/or password", 403)
        newpass = request.form.get("newpass")
        confirmation = request.form.get("confirmation")
        if not newpass:
            return apology("Please enter the new password")
        if newpass != confirmation:
            return apology("New Passwords don't match")
        if newpass == oldpass:
            return apology("New Passwords is the same as before")
        newpass = generate_password_hash(newpass)
        db.execute("UPDATE users SET hash = ? WHERE username = ?", newpass, username)
        return redirect("/login")
    else:
        return render_template("pass_change.html")

@app.route("/buy_sell", methods=["POST"])
def buy_sell():
    action = request.form.get('action')
    if action == 'buy2':
        return buy()
    if action == 'sell2':
        return sell()
