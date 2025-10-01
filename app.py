import mysql.connector
from flask import Flask, render_template,redirect, url_for, request, jsonify, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from db import get_db_connection
from config import Config
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import CSRFProtect
from flask import session, redirect, url_for, request


# import openai
import random


#Configuracion de Flask
app = Flask(__name__)
app.config.from_object('config.Config')
app.config['SECRET_KEY'] = 'interfector'
csrf = CSRFProtect(app)

#Configuracion de Flask - login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"  #Aqui redirige a login.html sino esta autenticado
login_manager.login_message = "Por favor, inicia sesión para acceder a esta página."
login_manager.login_message_category = "info"

# print("Cargando el tokenizador")
# tokenizer = AutoTokenizer.from_pretrained("EleutherAI/gpt-neo-1.3B")


# generator = pipeline("text-generation", model="EleutherAI/gpt-neo-1.3B")
#Definir el modelo de usuario
class User(UserMixin):
    def __init__(self, id, rol_id=None):
        self.id = id
        self.rol_id = rol_id

#Cargar el usuario desde la base de datos
@login_manager.user_loader
def load_user(user_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT id FROM Usuario_t WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()
    if user:
        return User(user[0], user[1])
    return None


# # Logo
# @app.route('/favicon.ico')
# def favicon():
#     return app.send_static_file('favicon.ico')


#Ruta para la pagina de inicio de sesion osea el login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']  #username es una variable que toma el valor del input del formulario
        password = request.form['password']  #password es una variable que toma el valor del input del formulario

        # Verificar las credenciales del usuario
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id, password FROM Usuario_t WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        if user:
            # Extraer el ID de usuario y la contraseña hasheada
            user_id, hashed_password = user
            print("Se está verificando la contraseña")

            # Verificar si la contraseña es correcta
            if check_password_hash(hashed_password, password):
                # Guardar el ID del usuario en la sesión
                session['user_id'] = user_id
                print(f"Inicio de sesión exitoso. User ID: {session['user_id']}")
                print("Redirigiendo a la pagina principal")
                return redirect(url_for('home'))
            else:
                flash("Contraseña incorrecta, intenta nuevamente.", "danger")
                print("Contraseña incorrecta")
        else:
            flash("Nombre de usuario no encontrado. Intenta nuevamente.", "danger")
            print("Nombre de usuario no encontrado")
    return render_template('login.html')



# Ruta para la pagina de registro
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'] #username es una variable que toma el valor del input del formulario
        password = request.form['password'] #password es una variable que toma el valor del input del formulario
        fullname = request.form['fullname'] #fullname es una variable que toma el valor del input del formulario
        rol_id = request.form['rol_id'] #rol_nombre es una variable que toma el valor del input del formulario
        # Verificar si el nombre de usuario ya está registrado
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM Usuario_t WHERE username = %s", (username,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                flash('El nombre de usuario ya está registrado. Intenta con otro.', 'danger')
                cursor.close()
                connection.close()
                return redirect(url_for('register'))
            
            # Encriptar la contraseña
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
            
            # Crear un nuevo usuario
            query = "INSERT INTO Usuario_t (username, password, fullname, rol_id) VALUES (%s, %s, %s, %s)"
            try:
                cursor.execute(query, (username, hashed_password, fullname, rol_id))
                connection.commit()
                flash('Usuario registrado correctamente', 'success')
                print("se registro el usuario correctamente")
                cursor.close()
                connection.close()
                return redirect(url_for('login'))  # Redirigir al login después del registro
            except Exception as e:
                connection.rollback()
                flash(f'Error al registrar el usuario: {str(e)}', 'danger')
                print("No se pudo registrar el nuevo usuario xD")
                cursor.close()
                connection.close()
                return redirect(url_for('register'))
        else:
            flash("No se pudo conectar a la base de datos", 'danger')
            print("no se pudo conectar a la base de datos")
            return redirect(url_for('register'))

    return render_template('register.html')


# Pagina de inicio
@app.route('/home')
def home():
    print("Cargando la home page")
    print(f"Usuario actual: {session.get('user_id')}")
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirigir si no está autenticado
    return render_template('home.html')


# Ruta para cerrar sesión y eliminar productos temporales
# Ruta para cerrar sesión y manejar inventarios
@app.route('/logout', methods=['POST'])
@login_required
def logout():
    session.pop('user_id', None)
    logout_user()
    flash('Has cerrado sesión correctamente.', 'success')
    return redirect(url_for('login'))


# Configurar ruta raiz
@app.route('/')
def index():
    return redirect(url_for('login'))  # Redirige al login

if __name__ == '__main__':
    app.run(debug=True)