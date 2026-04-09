from flask import Flask, url_for, abort
from flask import request
from forms.user import RegisterForm
from flask  import render_template
from loginform import LoginForm
from flask import redirect
from data import  db_session
from data.departments import Department
from data.Jobs import Jobs
from data.users import User
from data.news import News
from data.departments import Department
from forms.user import RegisterForm
from flask import make_response
from flask_login import LoginManager
from flask_login import login_user
from flask_login import login_user, current_user, login_required
from forms.news import NewsForm
from forms.departments import DepartmentsForm
from data import db_session, news_api, user_api, city_from_api
from sqlalchemy_serializer import SerializerMixin
from flask import jsonify




db_session.global_init("db/blogs.db")
db_sess = db_session.create_session()


app = Flask(__name__)
app.config['SECRET_KEY'] = 'yandexlyceum_secret_key'

login_manager = LoginManager()
login_manager.init_app(app)

@app.route('/')
def index():
    """current_user — специальный объект Flask-Login, который всегда знает кто сейчас залогинен"""
    departments = db_sess.query(Department)#Если не залогинен — только публичные

    return render_template("index.html", departments=departments)#render_template — берёт файл index.html из папки
                                                                    # templates/ и передаёт туда переменную news, чтобы шаблон мог её отобразить


@app.route('/register', methods=['GET', 'POST'])# роут принимает два типа запросов: GET (открыть страницу) и POST (отправить форму)
def reqister():
    form = RegisterForm()#  создаёт объект формы
    if form.validate_on_submit():#возвращает True только если: запрос POST и все поля формы заполнены правильно
        if form.password.data != form.password_again.data:# Если пароли не совпадают — возвращаем ту же страницу с сообщением об ошибке
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   message="Пароли не совпадают")
        if db_sess.query(User).filter(User.email == form.email.data).first():#Ищем в таблице users пользователя с таким же email
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   message="Такой пользователь уже есть")
        user = User(name=form.name.data, email=form.email.data, about=form.about.data) # Создаём объект User с данными из формы
        user.set_password(form.password.data) # хеширует пароль и сохраняет в hashed_password (пароль в открытом виде не хранится)
        db_sess.add(user)#  добавляет пользователя в сессию (пока только в памяти)
        db_sess.commit() # записывает в базу данных на диск
        return redirect('/login') # перенаправляет на страницу входа
    return render_template('register.html', title='Регистрация', form=form)


@login_manager.user_loader
def load_user(user_id): # Flask-Login вызывает эту функцию при каждом запросе автоматически, Берёт user_id из куки сессии браузера
    return db_sess.get(User,user_id)# Возвращает объект User — он становится доступен как current_user везде в коде,
                                    # Если пользователь не найден — возвращает None и current_user будет анонимным

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit(): #возвращает True только если: запрос POST и все поля формы заполнены правильно
        user = db_sess.query(User).filter(User.email == form.email.data).first() # :#Ищем в таблице users пользователя с таким же email
        if user and user.check_password(form.password.data): #сначала проверяем что пользователь вообще найден,
                                                            # потом хеширует введённый пароль и сравнивает с hashed_password в БД
            login_user(user, remember=form.remember_me.data) #создаёт сессию, записывает куку в браузер.
                                                            #Если remember=True — кука живёт долго, если False — удаляется при закрытии браузера
            return redirect("/")
        return render_template('login.html', message="Неправильный логин или пароль", form=form)# Если email не найден или пароль неверный — показываем ту же страницу с сообщением об ошибке
    return render_template('login.html', title='Авторизация', form=form)


@app.route('/news',  methods=['GET', 'POST'])
@login_required
def add_news():
    form = NewsForm()
    if form.validate_on_submit(): #возвращает True только если: запрос POST и все поля формы заполнены правильно
        news = News()
        news.title = form.title.data
        news.content = form.content.data
        news.is_private = form.is_private.data
        current_user.news.append(news)
        db_sess.merge(current_user)
        db_sess.commit()
        return redirect('/')
    return render_template('news.html', title='Добавление новости',
                           form=form)


@app.route('/news/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_news(id):
    form = NewsForm()
    if request.method == "GET":
        db_sess = db_session.create_session()
        news = db_sess.query(News).filter(News.id == id,
                                          News.user == current_user
                                          ).first()
        if news:
            form.title.data = news.title
            form.content.data = news.content
            form.is_private.data = news.is_private
        else:
            abort(404)
    if form.validate_on_submit():
        db_sess = db_session.create_session()
        news = db_sess.query(News).filter(News.id == id,
                                          News.user == current_user
                                          ).first()
        if news:
            news.title = form.title.data
            news.content = form.content.data
            news.is_private = form.is_private.data
            db_sess.commit()
            return redirect('/')
        else:
            abort(404)
    return render_template('news.html',
                           title='Редактирование новости',
                           form=form
                           )

@app.route('/news_delete/<int:id>', methods=['GET', 'POST'])
@login_required
def news_delete(id):
    news = db_sess.query(News).filter(News.id == id,
                                      News.user == current_user
                                      ).first()
    if news:
        db_sess.delete(news)
        db_sess.commit()
    else:
        abort(404)
    return redirect('/')

@app.route('/departments',  methods=['GET', 'POST'])
@login_required
def add_departments():
    form = DepartmentsForm()
    if form.validate_on_submit(): #возвращает True только если: запрос POST и все поля формы заполнены правильно
        departments = Department()
        departments.title = form.title.data
        departments.chief = form.chief.data
        departments.email = form.email_chief.data
        departments.members = form.members.data
        current_user.departments.append(departments)
        db_sess.merge(current_user)
        db_sess.commit()
        return redirect('/')
    return render_template('departments.html', title='Добавление депортамента',
                           form=form)

@app.route('/departments/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_departments(id):
    form = DepartmentsForm()
    if request.method == "GET":
        db_sess = db_session.create_session()
        departments = db_sess.query(Department).filter(Department.id == id,
                                          Department.user == current_user
                                          ).first()
        if departments:
            form.title.data = departments.title
            form.chief.data = departments.chief
            form.email_chief.data = departments.email
            form.members.data = departments.members
        else:
            abort(404)
    if form.validate_on_submit():
        db_sess = db_session.create_session()
        departments = db_sess.query(Department).filter(Department.id == id,
                                          Department.user == current_user
                                          ).first()
        if departments:
            departments.title = form.title.data
            departments.chief = form.chief.data
            departments.email = form.email_chief.data
            db_sess.commit()
            return redirect('/')
        else:
            abort(404)
    return render_template('departments.html',
                           title='Редактирование депортамента',
                           form=form
                           )

@app.route('/departments_delete/<int:id>', methods=['GET', 'POST'])
@login_required
def departments_delete(id):
    departments = db_sess.query(Department).filter(Department.id == id,
                                      Department.user == current_user
                                      ).first()
    if departments:
        db_sess.delete(departments)
        db_sess.commit()
    else:
        abort(404)
    return redirect('/')


@app.errorhandler(404)
def not_found(error):
    return make_response(jsonify({'error': 'Not found'}), 404)


@app.errorhandler(400)
def bad_request(_):
    return make_response(jsonify({'error': 'Bad Request'}), 400)


app.register_blueprint(news_api.blueprint)
#app.register_blueprint(city_from_api.blueprint)
app.register_blueprint(city_from_api.blueprint)

if __name__ == '__main__':
    app.run(port=8080, host='127.0.0.1')