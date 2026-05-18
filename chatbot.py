import os

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


DEFAULT_OPENAI_MODEL = "gpt-5"


def _normalize(message):
    return (message or "").strip().lower()


def _product_names(products, category=None, keyword=None, limit=3):
    if not products:
        return []

    result = []
    for product in products:
        text = f"{product.name} {product.category} {product.description}".lower()
        category_matches = not category or product.category.lower() == category.lower()
        keyword_matches = not keyword or keyword.lower() in text
        if category_matches and keyword_matches:
            result.append(product.name)
        if len(result) >= limit:
            break
    return result


def _format_recommendations(names):
    if not names:
        return ""
    return " Подходящие товары: " + ", ".join(names) + "."


def get_demo_bot_response(message, products=None):
    """Простой demo-бот: анализирует ключевые слова и возвращает готовую рекомендацию."""
    text = _normalize(message)

    if not text:
        return "Напишите, какой товар или стиль вас интересует, и я помогу с выбором."

    if any(word in text for word in ["доставка", "доставк", "курьер", "адрес"]):
        return (
            "Доставка оформляется при подтверждении заказа. Укажите имя, телефон "
            "и адрес, а менеджер свяжется с вами для уточнения времени."
        )

    if any(word in text for word in ["оплата", "оплат", "карта", "налич"]):
        return (
            "В demo-версии оплата фиксируется как заказ без онлайн-платежа. "
            "Для реального проекта можно подключить Payme, Click, Stripe или другой сервис."
        )

    if any(word in text for word in ["размер", "размеры", "xs", "xl", "m", "l"]):
        sizes = sorted({product.size for product in products or []})
        size_text = ", ".join(sizes[:8]) if sizes else "XS, S, M, L, XL, 42-44"
        return (
            f"Размеры указаны в карточке каждого товара. Сейчас в каталоге встречаются: "
            f"{size_text}. Если сомневаетесь, выбирайте модель с запасом по посадке."
        )

    if any(word in text for word in ["зима", "зим", "холод", "куртка", "пуховик"]):
        names = _product_names(products, category="Куртки")
        return (
            "Для зимы рекомендую категорию 'Куртки': утепленные модели лучше держат тепло "
            "и хорошо сочетаются с джинсами или ботинками."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["лето", "летн", "футболка", "жара", "легк"]):
        names = _product_names(products, category="Футболки")
        return (
            "Для лета подойдут футболки из хлопка, свободные платья и легкие аксессуары. "
            "Начните с категории 'Футболки'."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["обувь", "кроссов", "ботин", "кеды"]):
        names = _product_names(products, category="Обувь")
        return (
            "В категории 'Обувь' можно подобрать кроссовки для повседневного образа "
            "или ботинки для прохладной погоды."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["спорт", "спортив", "трениров", "зал"]):
        names = _product_names(products, keyword="спорт")
        return (
            "Для спортивного стиля выбирайте кроссовки, базовые футболки и удобные джинсы. "
            "Такой комплект подойдет для города и активного дня."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["классик", "офис", "делов", "костюм"]):
        names = _product_names(products, category="Костюмы")
        return (
            "Для классического стиля советую костюмы, лаконичные платья и нейтральные аксессуары. "
            "Они выглядят уместно в офисе, на учебе и на встречах."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["платье", "платья"]):
        names = _product_names(products, category="Платья")
        return (
            "Платья хорошо подходят для аккуратного повседневного или вечернего образа. "
            "Посмотрите модели с универсальной посадкой."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["джинсы", "джинс"]):
        names = _product_names(products, category="Джинсы")
        return (
            "Джинсы легко комбинировать с футболками, куртками и кроссовками. "
            "Для базового гардероба лучше выбирать прямой или relaxed fit."
            + _format_recommendations(names)
        )

    if any(word in text for word in ["товары", "каталог", "есть", "ассортимент"]):
        categories = sorted({product.category for product in products or []})
        category_text = ", ".join(categories) if categories else "куртки, футболки, обувь, платья, джинсы"
        return f"В каталоге есть такие категории: {category_text}. Могу помочь выбрать товар под сезон или стиль."

    return (
        "Извините, я пока не понял ваш запрос. "
        "Попробуйте уточнить, какой товар вас интересует."
    )


def _catalog_context(products):
    if not products:
        return "Каталог пока пуст."

    rows = []
    for product in products[:12]:
        rows.append(
            f"- {product.name}; категория: {product.category}; "
            f"размеры: {product.size}; цена: {product.price:.0f} сум; "
            f"описание: {product.description[:160]}"
        )
    return "\n".join(rows)


def _get_openai_answer(message, products=None):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None

    client = OpenAI(api_key=api_key)
    model = os.environ.get("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)
    catalog = _catalog_context(products or [])

    instructions = (
        "Ты AI-консультант учебного маркетплейса одежды StyleMate AI. "
        "Отвечай на русском языке, дружелюбно и кратко. "
        "Помогай выбрать одежду по сезону, стилю, размеру, доставке и оплате. "
        "Рекомендуй только товары и категории из переданного каталога. "
        "Если точного товара нет, предложи ближайшую категорию. "
        "Не придумывай скидки, наличие, сроки доставки и способы оплаты, которых нет в проекте."
    )

    user_input = (
        "Каталог товаров:\n"
        f"{catalog}\n\n"
        "Правила магазина: доставка оформляется при создании заказа, "
        "онлайн-оплата в demo-версии не подключена.\n\n"
        f"Вопрос пользователя: {message}"
    )

    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=user_input,
    )
    return response.output_text.strip()


def get_bot_response(message, products=None):
    try:
        ai_answer = _get_openai_answer(message, products)
        if ai_answer:
            return ai_answer
    except Exception:
        # Для учебного MVP важно, чтобы чат работал даже без доступа к API.
        pass

    return get_demo_bot_response(message, products)
