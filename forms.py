from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DecimalField,
    EmailField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from models import User


CATEGORY_CHOICES = [
    ("Куртки", "Куртки"),
    ("Футболки", "Футболки"),
    ("Обувь", "Обувь"),
    ("Платья", "Платья"),
    ("Джинсы", "Джинсы"),
    ("Костюмы", "Костюмы"),
    ("Аксессуары", "Аксессуары"),
]


SIZE_CHOICES = [
    ("XS", "XS"),
    ("S", "S"),
    ("M", "M"),
    ("L", "L"),
    ("XL", "XL"),
    ("XXL", "XXL"),
    ("42", "42"),
    ("43", "43"),
    ("44", "44"),
    ("Универсальный", "Универсальный"),
]


class RegistrationForm(FlaskForm):
    username = StringField(
        "Имя пользователя",
        validators=[DataRequired(), Length(min=3, max=80)],
    )
    email = EmailField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField(
        "Пароль",
        validators=[DataRequired(), Length(min=6, max=128)],
    )
    confirm_password = PasswordField(
        "Повторите пароль",
        validators=[DataRequired(), EqualTo("password", message="Пароли не совпадают.")],
    )
    submit = SubmitField("Зарегистрироваться")

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError("Пользователь с таким именем уже существует.")

    def validate_email(self, email):
        if User.query.filter_by(email=email.data).first():
            raise ValidationError("Этот email уже используется.")


class LoginForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Пароль", validators=[DataRequired()])
    remember = BooleanField("Запомнить меня")
    submit = SubmitField("Войти")


class ProductForm(FlaskForm):
    name = StringField("Название", validators=[DataRequired(), Length(max=140)])
    category = SelectField("Категория", choices=CATEGORY_CHOICES, validators=[DataRequired()])
    size = StringField(
        "Доступные размеры",
        validators=[DataRequired(), Length(max=120)],
        description="Например: S, M, L или 42, 43, 44",
    )
    price = DecimalField(
        "Цена",
        places=2,
        validators=[DataRequired(), NumberRange(min=1)],
    )
    description = TextAreaField("Описание", validators=[DataRequired(), Length(min=20)])
    image = StringField("URL изображения", validators=[DataRequired(), Length(max=255)])
    submit = SubmitField("Сохранить товар")


class CheckoutForm(FlaskForm):
    full_name = StringField("ФИО", validators=[DataRequired(), Length(max=140)])
    phone = StringField("Телефон", validators=[DataRequired(), Length(min=7, max=40)])
    address = TextAreaField("Адрес доставки", validators=[DataRequired(), Length(max=255)])
    submit = SubmitField("Подтвердить заказ")


class QuantityForm(FlaskForm):
    quantity = IntegerField(
        "Количество",
        validators=[DataRequired(), NumberRange(min=1, max=20)],
    )
    submit = SubmitField("Обновить")


class CatalogFilterForm(FlaskForm):
    search = StringField("Поиск", validators=[Optional(), Length(max=120)])
    category = SelectField("Категория", choices=[], validators=[Optional()])
    size = SelectField("Размер", choices=[], validators=[Optional()])
    min_price = DecimalField("Цена от", places=2, validators=[Optional(), NumberRange(min=0)])
    max_price = DecimalField("Цена до", places=2, validators=[Optional(), NumberRange(min=0)])
    submit = SubmitField("Применить")

