from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
from database import db, User, Travel

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///travel_diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db.init_app(app)

with app.app_context():
    db.create_all()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Пожалуйста, войдите в систему', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    travels = Travel.query.order_by(Travel.created_at.desc()).all()
    return render_template('index.html', travels=travels)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not username or not email or not password:
            flash('Все поля обязательны для заполнения', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Пользователь с таким именем уже существует', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email уже зарегистрирован', 'error')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Регистрация успешна! Теперь войдите в систему', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Произошла ошибка при регистрации', 'error')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'С возвращением, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверное имя пользователя или пароль', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))

@app.route('/travel/create', methods=['GET', 'POST'])
@login_required
def create_travel():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        location = request.form.get('location')
        cost = request.form.get('cost')
        places_to_visit = request.form.get('places_to_visit')
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_filename = filename
        
        try:
            new_travel = Travel(
                title=title,
                description=description,
                location=location,
                cost=float(cost) if cost else None,
                places_to_visit=places_to_visit if places_to_visit else None,
                image_filename=image_filename,
                start_date=datetime.strptime(start_date, '%Y-%m-%d').date(),
                end_date=datetime.strptime(end_date, '%Y-%m-%d').date(),
                user_id=int(session['user_id'])
            )
            
            db.session.add(new_travel)
            db.session.commit()
            flash('Путешествие успешно добавлено!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при сохранении: {str(e)}', 'error')
            return redirect(url_for('create_travel'))
    
    return render_template('create_travel.html')

@app.route('/travel/<int:travel_id>')
def travel_detail(travel_id):
    travel = Travel.query.get_or_404(travel_id)
    author = User.query.get(travel.user_id)
    return render_template('travel_detail.html', travel=travel, author=author)

@app.route('/my-travels')
@login_required
def my_travels():
    travels = Travel.query.filter_by(user_id=int(session['user_id'])).order_by(Travel.created_at.desc()).all()
    return render_template('my_travels.html', travels=travels)

@app.route('/travel/<int:travel_id>/delete', methods=['POST'])
@login_required
def delete_travel(travel_id):
    travel = Travel.query.get_or_404(travel_id)
    
    if travel.user_id != int(session['user_id']):
        flash('У вас нет прав для удаления этого путешествия', 'error')
        return redirect(url_for('index'))
    
    try:
        if travel.image_filename:
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], travel.image_filename)
            if os.path.exists(file_path):
                os.remove(file_path)
        
        db.session.delete(travel)
        db.session.commit()
        flash('Путешествие удалено', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Ошибка при удалении: {str(e)}', 'error')
    
    return redirect(url_for('my_travels'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)