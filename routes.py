from functools import wraps

from flask import abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from chatbot import get_bot_response
from forms import CheckoutForm, LoginForm, ProductForm, RegistrationForm
from models import CartItem, Order, OrderItem, Product, User, db


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return view_func(*args, **kwargs)

    return wrapper


def _get_cart_total(user):
    return sum(item.product.price * item.quantity for item in user.cart_items)


def _product_sizes(product):
    return [size.strip() for size in product.size.split(",") if size.strip()]


def register_routes(app):
    @app.context_processor
    def inject_cart_count():
        if current_user.is_authenticated:
            cart_count = sum(item.quantity for item in current_user.cart_items)
        else:
            cart_count = 0
        return {"cart_count": cart_count}

    @app.template_filter("money")
    def money(value):
        return f"{float(value):,.0f}".replace(",", " ") + " сум"

    @app.route("/")
    def index():
        popular_products = Product.query.order_by(Product.id.asc()).limit(6).all()
        categories = [
            category[0]
            for category in Product.query.with_entities(Product.category)
            .distinct()
            .order_by(Product.category.asc())
            .all()
        ]
        return render_template(
            "index.html",
            popular_products=popular_products,
            categories=categories,
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("profile"))

        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(username=form.username.data, email=form.email.data.lower())
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Регистрация прошла успешно. Теперь войдите в аккаунт.", "success")
            return redirect(url_for("login"))

        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("profile"))

        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower()).first()
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember.data)
                flash("Вы вошли в аккаунт.", "success")
                next_page = request.args.get("next")
                return redirect(next_page or url_for("profile"))
            flash("Неверный email или пароль.", "danger")

        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Вы вышли из аккаунта.", "info")
        return redirect(url_for("index"))

    @app.route("/catalog")
    def catalog():
        search = request.args.get("search", "").strip()
        category = request.args.get("category", "").strip()
        size = request.args.get("size", "").strip()
        min_price = request.args.get("min_price", "").strip()
        max_price = request.args.get("max_price", "").strip()

        products_query = Product.query

        if search:
            like_query = f"%{search}%"
            products_query = products_query.filter(
                db.or_(
                    Product.name.ilike(like_query),
                    Product.description.ilike(like_query),
                )
            )

        if category:
            products_query = products_query.filter(Product.category == category)

        if size:
            products_query = products_query.filter(Product.size.ilike(f"%{size}%"))

        try:
            if min_price:
                products_query = products_query.filter(Product.price >= float(min_price))
            if max_price:
                products_query = products_query.filter(Product.price <= float(max_price))
        except ValueError:
            flash("Цена должна быть числом.", "warning")

        products = products_query.order_by(Product.name.asc()).all()
        categories = [
            row[0]
            for row in Product.query.with_entities(Product.category)
            .distinct()
            .order_by(Product.category.asc())
            .all()
        ]
        sizes = ["XS", "S", "M", "L", "XL", "XXL", "42", "43", "44", "Универсальный"]

        return render_template(
            "catalog.html",
            products=products,
            categories=categories,
            sizes=sizes,
            selected={
                "search": search,
                "category": category,
                "size": size,
                "min_price": min_price,
                "max_price": max_price,
            },
        )

    @app.route("/product/<int:product_id>")
    def product_detail(product_id):
        product = Product.query.get_or_404(product_id)
        return render_template(
            "product.html",
            product=product,
            product_sizes=_product_sizes(product),
        )

    @app.route("/cart/add/<int:product_id>", methods=["POST"])
    @login_required
    def add_to_cart(product_id):
        product = Product.query.get_or_404(product_id)
        quantity = request.form.get("quantity", 1, type=int)
        quantity = max(1, min(quantity, 20))

        cart_item = CartItem.query.filter_by(
            user_id=current_user.id,
            product_id=product.id,
        ).first()

        if cart_item:
            cart_item.quantity = min(cart_item.quantity + quantity, 20)
        else:
            cart_item = CartItem(
                user_id=current_user.id,
                product_id=product.id,
                quantity=quantity,
            )
            db.session.add(cart_item)

        db.session.commit()
        flash(f"Товар «{product.name}» добавлен в корзину.", "success")
        return redirect(request.referrer or url_for("catalog"))

    @app.route("/cart")
    @login_required
    def cart():
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = _get_cart_total(current_user)
        return render_template("cart.html", items=items, total=total)

    @app.route("/cart/update/<int:item_id>", methods=["POST"])
    @login_required
    def update_cart_item(item_id):
        item = CartItem.query.get_or_404(item_id)
        if item.user_id != current_user.id:
            abort(403)

        quantity = request.form.get("quantity", 1, type=int)
        if quantity <= 0:
            db.session.delete(item)
            flash("Товар удален из корзины.", "info")
        else:
            item.quantity = min(quantity, 20)
            flash("Количество обновлено.", "success")

        db.session.commit()
        return redirect(url_for("cart"))

    @app.route("/cart/remove/<int:item_id>", methods=["POST"])
    @login_required
    def remove_cart_item(item_id):
        item = CartItem.query.get_or_404(item_id)
        if item.user_id != current_user.id:
            abort(403)

        db.session.delete(item)
        db.session.commit()
        flash("Товар удален из корзины.", "info")
        return redirect(url_for("cart"))

    @app.route("/checkout", methods=["GET", "POST"])
    @login_required
    def checkout():
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        if not items:
            flash("Корзина пуста. Добавьте товары перед оформлением заказа.", "warning")
            return redirect(url_for("catalog"))

        form = CheckoutForm()
        total = _get_cart_total(current_user)

        if form.validate_on_submit():
            order = Order(
                user_id=current_user.id,
                full_name=form.full_name.data,
                phone=form.phone.data,
                address=form.address.data,
                total_price=total,
            )
            db.session.add(order)
            db.session.flush()

            for item in items:
                db.session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=item.product_id,
                        quantity=item.quantity,
                        price=item.product.price,
                    )
                )
                db.session.delete(item)

            db.session.commit()
            flash(f"Заказ №{order.id} оформлен. Спасибо за покупку!", "success")
            return redirect(url_for("profile"))

        return render_template("checkout.html", form=form, items=items, total=total)

    @app.route("/profile")
    @login_required
    def profile():
        orders = (
            Order.query.filter_by(user_id=current_user.id)
            .order_by(Order.created_at.desc())
            .all()
        )
        return render_template("profile.html", orders=orders)

    @app.route("/admin")
    @login_required
    @admin_required
    def admin_dashboard():
        products = Product.query.order_by(Product.id.desc()).all()
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return render_template(
            "admin.html",
            mode="dashboard",
            products=products,
            orders=orders,
        )

    @app.route("/admin/product/new", methods=["GET", "POST"])
    @login_required
    @admin_required
    def admin_product_new():
        form = ProductForm()
        if form.validate_on_submit():
            product = Product(
                name=form.name.data,
                category=form.category.data,
                size=form.size.data,
                price=float(form.price.data),
                description=form.description.data,
                image=form.image.data,
            )
            db.session.add(product)
            db.session.commit()
            flash("Товар добавлен.", "success")
            return redirect(url_for("admin_dashboard"))

        return render_template("admin.html", mode="form", form=form, product=None)

    @app.route("/admin/product/<int:product_id>/edit", methods=["GET", "POST"])
    @login_required
    @admin_required
    def admin_product_edit(product_id):
        product = Product.query.get_or_404(product_id)
        form = ProductForm(obj=product)

        if form.validate_on_submit():
            product.name = form.name.data
            product.category = form.category.data
            product.size = form.size.data
            product.price = float(form.price.data)
            product.description = form.description.data
            product.image = form.image.data
            db.session.commit()
            flash("Товар обновлен.", "success")
            return redirect(url_for("admin_dashboard"))

        return render_template("admin.html", mode="form", form=form, product=product)

    @app.route("/admin/product/<int:product_id>/delete", methods=["POST"])
    @login_required
    @admin_required
    def admin_product_delete(product_id):
        product = Product.query.get_or_404(product_id)
        if product.order_items:
            flash("Нельзя удалить товар, который уже есть в оформленных заказах.", "warning")
            return redirect(url_for("admin_dashboard"))

        db.session.delete(product)
        db.session.commit()
        flash("Товар удален.", "info")
        return redirect(url_for("admin_dashboard"))

    @app.route("/api/chatbot", methods=["POST"])
    def chatbot_api():
        data = request.get_json(silent=True) or {}
        message = data.get("message", "")
        products = Product.query.order_by(Product.name.asc()).all()
        return jsonify({"answer": get_bot_response(message, products)})
