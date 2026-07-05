from flask import Flask, flash, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import joblib
import pandas as pd
from flasgger import Swagger
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
 
app = Flask(__name__)
app.config['SWAGGER'] = {
    'title': "API Prédiction Automobile",
    'uiversion': 3,
    'description': "Interface de prédiction des prix du marché de l'occasion",
    'version': "1.0.0"
}
 
swagger = Swagger(app)  # doc accessible sur /apidocs
 
# Charger le modèle
model_dict = joblib.load('mon_ia_voitures_final.pkl')
modele = model_dict["modele"]
colonnes = model_dict["colonnes"]
 
# ================= JWT =================================
def generate_token(username):
    payload = {
        "user": username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
    }
    token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm="HS256")
    return token
 
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if "Authorization" in request.headers:
            bearer = request.headers["Authorization"]
            token = bearer.split(" ")[1]
 
        if not token:
            return jsonify({"error": "Token missing"}), 401
 
        try:
            jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
 
        return f(*args, **kwargs)
    return decorated
 
# ================= Endpoints =================================
 
@app.route('/')
def redirect_to_docs():
    return redirect(url_for('flasgger.apidocs'))
 
@app.route('/api/hello', methods=['GET'])
def hello():
    """
    Prédiction du prix d'un véhicule sur le marché de l'occasion Indien
    ---
    tags:
      - Modèle
    parameters:
      - name: body
        in: body
        required: true
        schema:
          id: Voiture
          properties:
            Marque:
              type: string
              example: "Maruti"
            Modele:
              type: string
              example: "Swift"
            Location:
              type: string
              example: "Mumbai"
            Year:
              type: integer
              example: 2014
            Kilometers_Driven:
              type: integer
              example: 70000
            Fuel_Type:
              type: string
              example: "Diesel"
            Transmission:
              type: string
              example: "Manual"
            Owner_Type:
              type: string
              example: "First"
            Mileage:
              type: string
              example: "23.4 kmpl"
            Engine:
              type: string
              example: "1248 CC"
            Power:
              type: string
              example: "74 bhp"
            Seats:
              type: integer
              example: 5
    responses:
      200:
        description: Retourne un message
        examples:
          application/json: {"message": "Bonjour"}
    """
    return jsonify({"message": "Bonjour"})
 
@app.route("/api/login", methods=["POST"])
def login():
    """
    Authentifie un utilisateur et renvoie un token JWT
    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "admin@example.com"
            password:
              type: string
              example: "1234"
    responses:
      200:
        description: Token JWT
        schema:
          type: object
          properties:
            token:
              type: string
      401:
        description: Identifiants invalides
    """
    data = request.get_json()
    email = data.get("username")
    password = data.get("password")
 
    # Vérifier dans la base SQLite
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT password FROM users WHERE email = ?", (email,))
    user = cur.fetchone()
    conn.close()
 
    if user and check_password_hash(user[0], password):
        token = generate_token(email)
        return jsonify({"token": token})
 
    return jsonify({"error": "Invalid credentials"}), 401
 
@app.route("/api/estimate", methods=['POST'])
@token_required
 
def estimate_api():
    input_data = request.get_json()
    print("Données reçues :", input_data)
 
    df_input = pd.DataFrame([input_data])
    df_input = df_input[colonnes]
 
    prediction = modele.predict(df_input)
    price = int(prediction[0])
 
    return jsonify({"price": price})
 
# ================= Main =================================
if __name__ == "__main__":
    app.run(port=5002, debug=True, use_reloader=False)
 