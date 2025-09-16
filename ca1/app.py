from flask import Flask, render_template, session, redirect, url_for, g, request
from flask_session import Session
from database import get_db, close_db
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from forms import RegistrationForm, LoginForm, ContactForm, WeddingForm, DepositForm, ChangePasswordForm, DeleteForm, AdminLoginForm, StockForm
import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "this-is-my-secret-key"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.teardown_appcontext(close_db)
app.config["RECAPTCHA_PUBLIC_KEY"] = "6LfSfZYpAAAAAH_TyD60YIJjcmGa2QDj0gCaQRbv"
app.config["RECAPTCHA_PRIVATE_KEY"] = "6LfSfZYpAAAAAJGYa9qphtHrKakqTZCDnn1Sy6C8"
Session(app)

"""
There are two types of user, administrators and customers. Customers can create an account by going to the account
section and clicking register when prompted to log in. Admins can login via the staff login link in the login page.
Admin ID = 1234
Admin Password = adminpassword
"""



@app.before_request
def load_logged_in_user():
    g.user = session.get("email", None)

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login", next=request.url))
        return view(*args, **kwargs)
    return wrapped_view

def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("admin_login", next=request.url))
        return view(*args, **kwargs)
    return wrapped_view

# Base Routes
@app.route("/")
def mainpage():
    return render_template("mainpage.html")

@app.route("/gallery")
def gallery():
    db = get_db()
    stock = db.execute("""SELECT * FROM other_stock WHERE quantity > 0;""").fetchall()
    return render_template("gallery.html", stock=stock)

@app.route("/cart")
def cart():
    message = None
    if "cart" not in session:
        session["cart"] = {}
    names = {}
    prices = {}
    db = get_db()
    total_price = 0
    for stock_id in session["cart"]:
        item = db.execute("""SELECT * FROM other_stock WHERE stock_id = ?""", (stock_id,)).fetchone()
        name = item["name"]
        price = item["price"]
        names[stock_id] = name
        prices[stock_id] = price
        if session["cart"][stock_id] > item['quantity']:
            message = "You have " + str(session["cart"][stock_id]) + " " + name + " in your cart, however we have only " + str(item['quantity']) + " in stock, please reduce the quantity in your cart."
        total_price = sum(prices.values())
    return render_template("cart.html", cart=session["cart"], names=names, prices=prices, total_price=total_price, message=message)

@app.route("/account")
@login_required
def account():
    return render_template("account.html", forename=session["name"])

@app.route("/contact", methods=["get", "post"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        name = form.name.data
        email = form.email.data
        message = form.message.data
        db = get_db()
        db.execute("""
            INSERT INTO customer_messages (customer_name, customer_email, message, date)
            VALUES (?, ?, ?, ?);
            """, (name, email, message, datetime.datetime.now()))
        db.commit()
        return render_template("contact.html", form=None, message="Thank you, your message has been submitted.")
    return render_template("contact.html", form=form, message="")

@app.route("/wedding", methods=["get", "post"])
@login_required
def wedding():    
    form = WeddingForm()
    if form.validate_on_submit():
        db = get_db()
        size = form.size.data
        metal = form.metal.data
        model = form.model.data
        item = db.execute("""SELECT * FROM wedding_rings WHERE stock_id = ?;""", (model,)).fetchone()
        price = item["price"]

        db.execute("""
            INSERT INTO wedding_ring_orders(customer_email, size, metal, model, price)
            VALUES (?, ?, ?, ?, ?);""",(session["email"], size, metal, model, price))
        db.commit()

        return redirect(url_for("account"))
    return render_template("wedding.html", form=form)


# Purchasing Routes
@app.route("/stock_detail/<int:stock_id>")
def stock_detail(stock_id):
    db = get_db()
    stock = db.execute("""
            SELECT * FROM other_stock
            WHERE stock_id = ?;""", (stock_id,)).fetchone()
    return render_template("stock_detail.html", stock=stock)

@app.route("/add_to_cart/<int:stock_id>")
def add_to_cart(stock_id):
    if "cart" not in session:
        session["cart"] = {}
    if stock_id not in session["cart"]:
        session["cart"][stock_id] = 1
    else:
        session["cart"][stock_id] += 1
    return redirect(url_for("cart"))

@app.route("/remove_from_cart/<int:stock_id>")
def remove_from_cart(stock_id):
    session["cart"].pop(stock_id)
    return redirect(url_for("cart"))

@app.route("/checkout")
@login_required
def checkout():
    if "cart" not in session or len(session["cart"]) == 0:
        return redirect(url_for('cart'))
    else:
        db =  get_db()
        for item in session["cart"]:
            db.execute("""UPDATE other_stock SET quantity = quantity - ? WHERE stock_id = ?;""", 
            (session["cart"][item], item))
        db.commit()
        session["cart"] = {}
        return render_template("thanks.html", name=session["name"])

# Account Routes
@app.route("/register", methods=["get", "post"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email.data
        forename = form.forename.data
        surname = form.surname.data
        password = form.password.data
        password2 = form.password2.data
        db = get_db()
        conflict_user = db.execute(
            """SELECT * FROM customers
                WHERE email = ?;""", (email,)).fetchone()
        if conflict_user is not None:
            form.email.errors.append("This email is already registered.")
        else:
            db.execute("""
            INSERT INTO customers (email, password, forename, surname)
            VALUES (?, ?, ?, ?);
            """, (email, generate_password_hash(password), forename, surname))
            db.commit()
            return redirect( url_for("login") )
    return render_template("register.html", form=form)

@app.route("/login", methods=["get", "post"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data
        db = get_db()
        user = db.execute("""
            SELECT * FROM customers
            WHERE email = ?;
        """, (email,)).fetchone()
        if user is None:
            form.email.errors.append("Email address not found")
        elif not check_password_hash(user["password"], password):
            form.password.errors.append("Incorrect password")
        else:
            session.clear()
            session["email"] = email
            session["name"] = user["forename"][0].upper() + user["forename"][1:]
            next_page = request.args.get("next")
            if not next_page:
                next_page = url_for("mainpage")
            return redirect(next_page)
    return render_template("login.html", form=form)

@app.route("/orders", methods=["get", "post"])
@login_required
def orders():
    form = DepositForm()
    db = get_db()
    orders = db.execute("""SELECT * FROM wedding_ring_orders WHERE customer_email = ?;""",(session["email"],)).fetchall()
    prices = []
    
    for item in orders:
        prices.append(item['price'])

    balance = sum(prices)

    if form.validate_on_submit():
        amount = form.deposit.data
        if amount > balance:
            form.deposit.errors.append("Deposit amount must be less than or equal to balance.")
        elif amount > 0:
            for item in orders:
                price = item['price']
                print(price)
                if amount < price:
                    price -= amount
                    amount = 0
                    print(price)
                else:
                    amount -= price
                    price = 0
                db.execute("""UPDATE wedding_ring_orders SET price = ? WHERE stock_id = ?;""", (price, item['stock_id']))
            db.commit()
            return redirect(url_for('orders'))
    return render_template("orders.html", form=form, balance=balance, orders=orders)

@app.route("/change_pass", methods=["get", "post"])
@login_required
def change_pass():
    form = ChangePasswordForm()
    form.currentPass.errors = list(form.currentPass.errors)
    message = ""
    if form.validate_on_submit():
        currentPass = form.currentPass.data
        NewPassword = form.NewPassword.data
        db = get_db()
        user = db.execute("""SELECT * FROM customers WHERE email = ?;""", (session["email"],)).fetchone()
        if currentPass == NewPassword:
            form.NewPassword.errors.append("New password is the same as old password.")
        elif not check_password_hash(user["password"], currentPass):
            form.currentPass.errors.append("Password incorrect")
        else:
            db.execute("""UPDATE customers SET password = ? WHERE email = ?;""",(generate_password_hash(NewPassword), session["email"]))
            db.commit()
            message = "Password changed succesfully"
    return render_template("change_pass.html",form=form, message=message)

@app.route("/logout")
def logout():
    session.clear()
    return redirect( url_for("login") )

@app.route("/delete", methods=["get", "post"])
@login_required
def delete():
    form = DeleteForm()
    if form.validate_on_submit():
        password = form.password.data
        deletePhrase = form.deletePhrase.data
        db = get_db()
        user = db.execute("""SELECT * FROM customers WHERE email = ?;""", (session["email"],)).fetchone()
        if not check_password_hash(user['password'], password):
            form.password.errors.append("Password incorrect")
        elif deletePhrase != "DELETE":
            form.deletePhrase.errors.append("If you wish to delete your account, please enter DELETE (case-sensitive)")
        else:
            db.execute("""DELETE FROM customers WHERE email = ?;""", (session["email"],))
            db.execute("""DELETE FROM wedding_ring_orders WHERE customer_email = ?;""", (session["email"],))
            db.commit()
            session.clear()
    return render_template("delete.html", form=form)


# Admin Routes
@app.route("/admin_login", methods=["get", "post"])
def admin_login():
    db = get_db()
    form = AdminLoginForm()
    check_admin = db.execute("SELECT * FROM admins;").fetchone()
    if check_admin is None:
        db.execute("""INSERT INTO admins(admin_id, admin_password, admin_name) VALUES(?, ?, ?);""",(1234,generate_password_hash("adminpassword"), 'John Doe'))
        db.commit()

    if form.validate_on_submit():

        admin_id = form.admin_id.data
        password = form.password.data
        admin_credentials = db.execute("""SELECT * FROM admins WHERE admin_id = ?;""", (admin_id,)).fetchone()

        if admin_credentials is None:
            form.admin_id.errors.append("Incorrect ID")
            return redirect(url_for('admin_login'))
        elif not check_password_hash(admin_credentials["admin_password"], password):
            form.password.errors.append("Incorrect Password")
            return redirect(url_for('admin_login'))
        else:
            session["admin"] = admin_credentials['admin_name']
            return render_template("admin_homepage.html")
    return render_template("admin_login.html", form=form)

@app.route("/view_message/<int:message_id>")
@admin_required
def view_message(message_id):
    db = get_db()
    message = db.execute("""SELECT * FROM customer_messages WHERE message_id = ?;""", (message_id,)).fetchone()
    return render_template("message.html", message=message)

@app.route("/view_messages")
@admin_required
def view_messages():
    db = get_db()
    messages = db.execute("""SELECT * FROM customer_messages ORDER BY date DESC;""").fetchall()
    return render_template("messages.html", messages=messages)

@app.route("/view_orders")
@admin_required
def view_orders():
    db =  get_db()
    orders = db.execute("""SELECT customer_email FROM wedding_ring_orders GROUP BY customer_email;""").fetchall()
    return render_template("view_orders.html", orders=orders, sorted_orders=None)

@app.route("/view_orders_by_customer/<customer_email>")
@admin_required
def view_orders_by_customer(customer_email):
    db = get_db()
    sorted_orders = db.execute("""SELECT * FROM wedding_ring_orders WHERE customer_email = ?;""", (customer_email,)).fetchall()
    return render_template("view_orders.html", orders=None, sorted_orders=sorted_orders)

@app.route("/manage_stock_homepage")
@admin_required
def manage_stock_homepage():
    db = get_db()
    stock = db.execute("""SELECT * FROM other_stock""").fetchall()
    return render_template("stock_management.html", stock=stock)

@app.route("/manage_stock/<int:stock_id>", methods=["get", "post"])
@admin_required
def manage_stock(stock_id):
    form = StockForm() 
    db = get_db()
    if form.validate_on_submit():
        quantity = form.quantity.data
        db.execute("""UPDATE other_stock SET quantity = ? WHERE stock_id = ?;""", (quantity, stock_id))
        db.commit()
        return redirect(url_for('manage_stock_homepage'))
    return render_template("manage_stock.html", form=form)
    
