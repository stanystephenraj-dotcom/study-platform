from flask import Flask, render_template, request, redirect, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

# DB config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# upload folder
app.config['UPLOAD_FOLDER'] = 'uploads'

db = SQLAlchemy(app)

# ---------------- DATABASE MODELS ----------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20), default='user')


class Resource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    subject = db.Column(db.String(100))
    description = db.Column(db.String(300))
    filename = db.Column(db.String(200))


# ---------------- ROUTES ----------------

@app.route('/')
def index():
    return redirect('/login')


# SIGNUP
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            password=request.form['password']
        )
        db.session.add(user)
        db.session.commit()
        return redirect('/login')

    return render_template('signup.html')


# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()

        if user:
            return redirect('/home')

    return render_template('login.html')


# HOME PAGE (VIEW FILES)
@app.route('/home')
def home():
    resources = Resource.query.all()
    return render_template('home.html', resources=resources)


# UPLOAD FILE
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        file = request.files['file']
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        new_file = Resource(
            title=request.form['title'],
            subject=request.form['subject'],
            description=request.form['description'],
            filename=filename
        )

        db.session.add(new_file)
        db.session.commit()

        return redirect('/home')

    return render_template('upload.html')


# DOWNLOAD FILE
@app.route('/uploads/<filename>')
def download(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# INIT DB
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)