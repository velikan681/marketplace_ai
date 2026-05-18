from app import app
from models import Product, User, db


PRODUCTS = [
    {
        "name": "Утепленная куртка Nord City",
        "category": "Куртки",
        "size": "S, M, L, XL",
        "price": 590000,
        "description": "Теплая зимняя куртка с плотной посадкой, высоким воротником и удобными карманами для холодной погоды.",
        "image": "https://images.unsplash.com/photo-1543076447-215ad9ba6923?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Легкая куртка Rain Shell",
        "category": "Куртки",
        "size": "S, M, L",
        "price": 410000,
        "description": "Легкая куртка для ветра и дождя, подходит для весны, осени и активных городских маршрутов.",
        "image": "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Футболка Cotton Basic",
        "category": "Футболки",
        "size": "XS, S, M, L, XL",
        "price": 95000,
        "description": "Базовая хлопковая футболка прямого кроя для летних образов, учебы, прогулок и повседневной носки.",
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Футболка Sport Move",
        "category": "Футболки",
        "size": "S, M, L, XL",
        "price": 120000,
        "description": "Спортивная футболка из легкой ткани, хорошо подходит для тренировок, прогулок и активного дня.",
        "image": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Кроссовки Urban Step",
        "category": "Обувь",
        "size": "42, 43, 44",
        "price": 430000,
        "description": "Повседневные кроссовки с мягкой подошвой для спортивного стиля, города и долгих прогулок.",
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Ботинки Winter Trail",
        "category": "Обувь",
        "size": "42, 43, 44",
        "price": 520000,
        "description": "Прочные ботинки для прохладной погоды, плотных джинсов, зимней куртки и городского casual-образа.",
        "image": "https://images.unsplash.com/photo-1608256246200-53e635b5b65f?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Платье Midi Flow",
        "category": "Платья",
        "size": "S, M, L",
        "price": 360000,
        "description": "Лаконичное платье длины миди для аккуратного повседневного образа, учебы, офиса и вечерней прогулки.",
        "image": "https://images.unsplash.com/photo-1496747611176-843222e1e57c?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Джинсы Straight Fit",
        "category": "Джинсы",
        "size": "S, M, L, XL",
        "price": 280000,
        "description": "Прямые джинсы средней посадки, которые легко сочетать с футболками, куртками, кроссовками и ботинками.",
        "image": "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Костюм Office Line",
        "category": "Костюмы",
        "size": "S, M, L",
        "price": 760000,
        "description": "Классический костюм для офиса, учебных презентаций и деловых встреч с аккуратной посадкой.",
        "image": "https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=900&q=80",
    },
    {
        "name": "Рюкзак City Pack",
        "category": "Аксессуары",
        "size": "Универсальный",
        "price": 220000,
        "description": "Городской рюкзак для ноутбука, учебы и коротких поездок, сочетается со спортивным и casual-стилем.",
        "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=900&q=80",
    },
]


def create_user(username, email, password, is_admin=False):
    user = User(username=username, email=email, is_admin=is_admin)
    user.set_password(password)
    db.session.add(user)
    return user


def reset_database():
    with app.app_context():
        db.drop_all()
        db.create_all()

        create_user("admin", "admin@example.com", "admin123", is_admin=True)
        create_user("demo_user", "demo@example.com", "demo123", is_admin=False)

        for product_data in PRODUCTS:
            db.session.add(Product(**product_data))

        db.session.commit()
        print("База данных создана: instance/marketplace.db")
        print("Админ: admin@example.com / admin123")
        print("Покупатель: demo@example.com / demo123")


if __name__ == "__main__":
    reset_database()

