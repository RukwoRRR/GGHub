from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from models import User


class RegisterForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[
        DataRequired(message='Введите имя'),
        Length(min=3, max=50, message='Имя от 3 до 50 символов')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Введите email'),
        Email(message='Некорректный email')
    ])
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Введите пароль'),
        Length(min=6, message='Пароль минимум 6 символов')
    ])
    confirm = PasswordField('Повторите пароль', validators=[
        DataRequired(message='Повторите пароль'),
        EqualTo('password', message='Пароли не совпадают')
    ])
    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Такое имя уже занято')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('Этот email уже зарегистрирован')


class LoginForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[
        DataRequired(message='Введите имя')
    ])
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Введите пароль')
    ])
    submit = SubmitField('Войти')

class ThreadForm(FlaskForm):
    title = StringField('Заголовок', validators=[
        DataRequired(message='Введите заголовок'),
        Length(min=5, max=200, message='Заголовок от 5 до 200 символов')
    ])
    game_tag = SelectField('Игра', choices=[
        ('CS2', 'CS2'),
        ('Dota 2', 'Dota 2'),
        ('Elden Ring', 'Elden Ring'),
        ('Minecraft', 'Minecraft'),
        ('Valorant', 'Valorant'),
        ('Другое', 'Другое'),
    ], validators=[DataRequired(message='Выберите игру')])
    body = TextAreaField('Текст обсуждения', validators=[
        DataRequired(message='Введите текст'),
        Length(min=10, message='Минимум 10 символов')
    ])
    submit = SubmitField('Создать тему')


class CommentForm(FlaskForm):
    body = TextAreaField('Комментарий', validators=[
        DataRequired(message='Введите комментарий'),
        Length(min=2, max=2000, message='Комментарий от 2 до 2000 символов')
    ])
    submit = SubmitField('Отправить')

class ScreenshotForm(FlaskForm):
    image = FileField('Изображение', validators=[
        FileRequired(message='Выберите файл'),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], message='Только изображения (jpg, png, gif, webp)')
    ])
    description = StringField('Описание', validators=[
        Length(max=500, message='Максимум 500 символов')
    ])
    game_tag = SelectField('Игра', choices=[
        ('CS2', 'CS2'),
        ('Dota 2', 'Dota 2'),
        ('Elden Ring', 'Elden Ring'),
        ('Minecraft', 'Minecraft'),
        ('Valorant', 'Valorant'),
        ('Другое', 'Другое'),
    ], validators=[DataRequired(message='Выберите игру')])
    submit = SubmitField('Загрузить скриншот')

class GuideForm(FlaskForm):
    title = StringField('Заголовок', validators=[
        DataRequired(message='Введите заголовок'),
        Length(min=5, max=200, message='Заголовок от 5 до 200 символов')
    ])
    category = SelectField('Категория', choices=[
        ('Прохождения', 'Прохождения'),
        ('Билды', 'Билды'),
        ('Тактики', 'Тактики'),
        ('Настройки', 'Настройки'),
        ('Другое', 'Другое'),
    ], validators=[DataRequired(message='Выберите категорию')])
    body = TextAreaField('Текст гайда', validators=[
        DataRequired(message='Введите текст'),
        Length(min=20, message='Минимум 20 символов')
    ])
    submit = SubmitField('Сохранить')