from flask import Flask, render_template, request, redirect, session
from datetime import datetime
from pymongo import MongoClient
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "skin_ritual_secret_key"

client = MongoClient("mongodb://localhost:27017/")
db = client["skin_ritual_db"]

products_collection = db["products"]
users_collection = db["users"]
cart_collection = db["cart"]
orders_collection = db["orders"]

def is_admin():
    return session.get("user_role") == "admin"

@app.route("/")
def home():
    bestsellers = list(products_collection.find({"is_bestseller": True}))
    return render_template("index.html", bestsellers=bestsellers)


@app.route("/catalog")
def catalog():
    selected_category = request.args.get("category")
    search_query = request.args.get("search")

    query = {}

    if selected_category:
        query["category"] = selected_category

    if search_query:
        query["$or"] = [
            {"name": {"$regex": search_query, "$options": "i"}},
            {"brand": {"$regex": search_query, "$options": "i"}},
            {"description": {"$regex": search_query, "$options": "i"}},
            {"category": {"$regex": search_query, "$options": "i"}}
        ]

    products = list(products_collection.find(query))

    return render_template(
        "catalog.html",
        products=products,
        selected_category=selected_category,
        search_query=search_query
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        existing_user = users_collection.find_one({"email": email})

        if existing_user:
            return render_template(
                "register.html",
                error="Користувач з таким email вже існує."
            )

        hashed_password = generate_password_hash(password)

        user = {
            "name": name,
            "email": email,
            "password": hashed_password,
            "role": "user"
        }

        users_collection.insert_one(user)

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = users_collection.find_one({"email": email})

        if user and check_password_hash(user["password"], password):
            session["user_id"] = str(user["_id"])
            session["user_name"] = user["name"]
            session["user_role"] = user["role"]

            return redirect("/catalog")

        return render_template(
            "login.html",
            error="Неправильний email або пароль."
        )

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/admin")
def admin_panel():
    if not is_admin():
        return redirect("/login")

    orders = list(orders_collection.find().sort("created_at", -1))
    products = list(products_collection.find())

    return render_template(
        "admin.html",
        orders=orders,
        products=products
    )


@app.route("/admin/order_status/<order_id>", methods=["POST"])
def update_order_status(order_id):
    if not is_admin():
        return redirect("/login")

    new_status = request.form["status"]

    orders_collection.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {"status": new_status}}
    )

    return redirect("/admin")


@app.route("/admin/product_quantity/<product_id>", methods=["POST"])
def update_product_quantity(product_id):
    if not is_admin():
        return redirect("/login")

    new_quantity = int(request.form["stock_quantity"])

    if new_quantity < 0:
        new_quantity = 0

    products_collection.update_one(
        {"_id": ObjectId(product_id)},
        {
            "$set": {
                "stock_quantity": new_quantity,
                "in_stock": new_quantity > 0
            }
        }
    )

    return redirect("/admin")


@app.route("/admin/product_plus/<product_id>")
def admin_product_plus(product_id):
    if not is_admin():
        return redirect("/login")

    products_collection.update_one(
        {"_id": ObjectId(product_id)},
        {
            "$inc": {"stock_quantity": 1},
            "$set": {"in_stock": True}
        }
    )

    return redirect("/admin")


@app.route("/admin/product_minus/<product_id>")
def admin_product_minus(product_id):
    if not is_admin():
        return redirect("/login")

    product = products_collection.find_one({"_id": ObjectId(product_id)})

    if product and product["stock_quantity"] > 0:
        new_quantity = product["stock_quantity"] - 1

        products_collection.update_one(
            {"_id": ObjectId(product_id)},
            {
                "$set": {
                    "stock_quantity": new_quantity,
                    "in_stock": new_quantity > 0
                }
            }
        )

    return redirect("/admin")

@app.route("/add_to_cart/<product_id>")
def add_to_cart(product_id):
    if "user_id" not in session:
        return redirect("/login")

    product = products_collection.find_one({"_id": ObjectId(product_id)})

    if not product:
        return redirect("/catalog")

    if product["stock_quantity"] <= 0:
        return redirect("/catalog")

    existing_cart_item = cart_collection.find_one({
        "user_id": session["user_id"],
        "product_id": product_id
    })

    if existing_cart_item:
        if existing_cart_item["quantity"] < product["stock_quantity"]:
            cart_collection.update_one(
                {"_id": existing_cart_item["_id"]},
                {"$inc": {"quantity": 1}}
            )
    else:
        cart_item = {
            "user_id": session["user_id"],
            "product_id": product_id,
            "quantity": 1
        }

        cart_collection.insert_one(cart_item)

    return redirect("/catalog")

@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect("/login")

    cart_items = list(cart_collection.find({"user_id": session["user_id"]}))

    products_in_cart = []
    total_price = 0

    for item in cart_items:
        product = products_collection.find_one({"_id": ObjectId(item["product_id"])})

        if product:
            item_total = product["price"] * item["quantity"]
            total_price += item_total

        products_in_cart.append({
            "cart_item_id": str(item["_id"]),
            "product_id": str(product["_id"]),
            "name": product["name"],
            "brand": product["brand"],
            "price": product["price"],
            "quantity": item["quantity"],
            "item_total": item_total,
            "image": product.get("image")
        })

    return render_template(
        "cart.html",
        products_in_cart=products_in_cart,
        total_price=total_price
    )
@app.route("/update_cart/<cart_item_id>/<action>")
def update_cart(cart_item_id, action):
    if "user_id" not in session:
        return redirect("/login")

    cart_item = cart_collection.find_one({
        "_id": ObjectId(cart_item_id),
        "user_id": session["user_id"]
    })

    if not cart_item:
        return redirect("/cart")

    if action == "plus":
        product = products_collection.find_one({
            "_id": ObjectId(cart_item["product_id"])
        })

        if product and cart_item["quantity"] < product["stock_quantity"]:
            cart_collection.update_one(
                {"_id": ObjectId(cart_item_id)},
                {"$inc": {"quantity": 1}}
            )

    elif action == "minus":
        if cart_item["quantity"] > 1:
            cart_collection.update_one(
                {"_id": ObjectId(cart_item_id)},
                {"$inc": {"quantity": -1}}
            )
        else:
            cart_collection.delete_one({
                "_id": ObjectId(cart_item_id),
                "user_id": session["user_id"]
            })

    return redirect("/cart")

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if "user_id" not in session:
        return redirect("/login")

    cart_items = list(cart_collection.find({"user_id": session["user_id"]}))

    if not cart_items:
        return redirect("/cart")

    user = users_collection.find_one({"_id": ObjectId(session["user_id"])})
    saved_delivery_info = user.get("delivery_info", {}) if user else {}

    products_in_cart = []
    total_price = 0

    for item in cart_items:
        product = products_collection.find_one({"_id": ObjectId(item["product_id"])})

        if product:
            item_total = product["price"] * item["quantity"]
            total_price += item_total

            products_in_cart.append({
                "name": product["name"],
                "brand": product["brand"],
                "price": product["price"],
                "quantity": item["quantity"],
                "item_total": item_total
            })

    if request.method == "POST":
        customer = {
            "last_name": request.form["last_name"],
            "first_name": request.form["first_name"],
            "middle_name": request.form["middle_name"],
            "phone": request.form["phone"],
            "city": request.form["city"],
            "delivery_service": request.form["delivery_service"],
            "warehouse": request.form["warehouse"]
        }

        order_items = []
        total_price = 0

        for item in cart_items:
            product = products_collection.find_one({"_id": ObjectId(item["product_id"])})

            if not product:
                return render_template(
                    "cart_error.html",
                    message="Один із товарів більше не доступний."
                )

            if item["quantity"] > product["stock_quantity"]:
                return render_template(
                    "cart_error.html",
                    message=f"Недостатньо товару '{product['name']}' на складі."
                )

            item_total = product["price"] * item["quantity"]
            total_price += item_total

            order_items.append({
                "product_id": str(product["_id"]),
                "name": product["name"],
                "brand": product["brand"],
                "price": product["price"],
                "quantity": item["quantity"],
                "item_total": item_total
            })

        order = {
            "user_id": session["user_id"],
            "user_name": session["user_name"],
            "customer": customer,
            "items": order_items,
            "total_price": total_price,
            "status": "Нове замовлення",
            "created_at": datetime.now()
        }

        orders_collection.insert_one(order)

        users_collection.update_one(
            {"_id": ObjectId(session["user_id"])},
            {"$set": {"delivery_info": customer}}
        )

        for item in cart_items:
            products_collection.update_one(
                {"_id": ObjectId(item["product_id"])},
                {"$inc": {"stock_quantity": -item["quantity"]}}
            )

        cart_collection.delete_many({"user_id": session["user_id"]})

        return render_template(
            "order_success.html",
            order=order
        )

    return render_template(
        "checkout.html",
        products_in_cart=products_in_cart,
        total_price=total_price,
        delivery_info=saved_delivery_info
    )

@app.route("/increase_quantity/<cart_item_id>")
def increase_quantity(cart_item_id):
    if "user_id" not in session:
        return redirect("/login")

    cart_item = cart_collection.find_one({
        "_id": ObjectId(cart_item_id),
        "user_id": session["user_id"]
    })

    if not cart_item:
        return redirect("/cart")

    product = products_collection.find_one({
        "_id": ObjectId(cart_item["product_id"])
    })

    if not product:
        return redirect("/cart")

    if cart_item["quantity"] < product["stock_quantity"]:
        cart_collection.update_one(
            {"_id": ObjectId(cart_item_id)},
            {"$inc": {"quantity": 1}}
        )

    return redirect("/cart")


@app.route("/decrease_quantity/<cart_item_id>")
def decrease_quantity(cart_item_id):
    if "user_id" not in session:
        return redirect("/login")

    cart_item = cart_collection.find_one({
        "_id": ObjectId(cart_item_id),
        "user_id": session["user_id"]
    })

    if not cart_item:
        return redirect("/cart")

    if cart_item["quantity"] > 1:
        cart_collection.update_one(
            {"_id": ObjectId(cart_item_id)},
            {"$inc": {"quantity": -1}}
        )
    else:
        cart_collection.delete_one({
            "_id": ObjectId(cart_item_id),
            "user_id": session["user_id"]
        })

    return redirect("/cart")

@app.route("/remove_from_cart/<cart_item_id>")
def remove_from_cart(cart_item_id):
    if "user_id" not in session:
        return redirect("/login")

    cart_collection.delete_one({
        "_id": ObjectId(cart_item_id),
        "user_id": session["user_id"]
    })

    return redirect("/cart")

@app.route("/product/<product_id>")
def product_detail(product_id):
    product = products_collection.find_one({"_id": ObjectId(product_id)})

    return render_template("product_detail.html", product=product)


print(app.url_map)

if __name__ == "__main__":
    app.run(debug=True)