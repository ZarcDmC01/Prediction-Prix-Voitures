from flask import Flask, render_template, request, redirect, url_for, session
import requests
from functools import wraps
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
from Nettoyage_OK import Cleaner

# --- Préparation des données pour les listes liées ---
path_data = r"data\train.csv"
df_raw = pd.read_csv(path_data) 
cleaner = Cleaner(df_raw)
df_clean = cleaner.separation_name(df_raw)

brands_dict = df_clean.groupby('Marque')['Modele'].unique().apply(list).to_dict()
brands_list = sorted(brands_dict.keys())
locations_list = sorted(df_clean['Location'].unique().tolist())

# =================================================================================

app = Flask(__name__)
app.secret_key = "super_secret_key_change_this"

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/')
def index():
    # On redirige vers l'accueil général
    return render_template('index.html')

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT id, password FROM users WHERE email = ?", (email,))
        user = cur.fetchone()
        conn.close()
        
        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            
            # 🔐 Appel API pour récupérer le fameux Token !
            try:
                login_response = requests.post(
                    "http://127.0.0.1:5002/api/login",
                    json={"username": email, "password": password},
                    timeout=5
                )
                if login_response.status_code == 200:
                    session["api_token"] = login_response.json()["token"]
                else:
                    return render_template("login.html", error="Erreur authentification API")
            except requests.exceptions.RequestException:
                return render_template("login.html", error="L'API est hors ligne")

            return redirect(url_for("dashboard"))
            
        return render_template("login.html", error="Email ou mot de passe incorrect")
        
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/Sign_Up", methods=["GET", "POST"])
def Sign_Up():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])
        
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                        (username, email, password))
            conn.commit()
        except:
            return render_template("Sign_Up.html", error="Cet email est déjà utilisé")
        conn.close()
        return redirect(url_for("login"))
        
    return render_template("Sign_Up.html")

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("DATAVIZ.html")

@app.route("/estimate", methods=['GET', 'POST'])
@login_required
def estimate():
    prediction = None
    tables = None
    error = None

    if request.method == "POST":
        try:
            data = {
                "Location": request.form["Location"],
                "Year": int(request.form["Year"]),
                "Kilometers_Driven": int(request.form["Kilometers_Driven"]),
                "Mileage": request.form["Mileage"],
                "Engine": request.form["Engine"],
                "Power": request.form["Power"],
                "Seats": int(request.form["Seats"]),
                "Marque": request.form["Marque"],
                "Modele": request.form["Modele"],
                "Fuel_Type": request.form["Fuel_Type"],
                "Transmission": request.form["Transmission"],
                "Owner_Type": request.form["Owner_Type"],
            }

            df_input = pd.DataFrame([data])
            tables = [df_input.to_html(classes="table table-striped")]
            
            # 🔐 Récupération du token dans la session
            token = session.get("api_token")
            
            if not token:
                error = "Utilisateur non authentifié auprès de l'API"
            else:
                headers = {"Authorization": f"Bearer {token}"}
                
                try:
                    response = requests.post(
                        "http://127.0.0.1:5002/api/estimate",
                        json=data,
                        headers=headers, # On montre le token au vigile !
                        timeout=5
                    )

                    if response.status_code == 200:
                        prediction = response.json().get("price")
                    elif response.status_code == 401:
                        error = "Votre session a expiré, veuillez vous reconnecter."
                        session.clear()
                    else:
                        error = f"Erreur API (Code: {response.status_code})"

                except requests.exceptions.RequestException:
                    error = "L'API de prédiction est hors ligne."

        except ValueError:
            error = "Erreur : Vérifiez que les champs numériques sont bien remplis."

    return render_template(
        "estimate.html", 
        brands=brands_list, 
        brands_dict=brands_dict,
        locations=locations_list,
        prediction=prediction,
        tables=tables,
        error=error
    )

if __name__ == "__main__":
    app.run(debug=True, port=5001)