from flask import Flask, jsonify, request, redirect, url_for
import sqlite3
import joblib
import pandas as pd
from flasgger import Swagger
import os
from functools import wraps
from werkzeug.security import check_password_hash
import jwt
import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")

# Configuration Swagger avec la case pour le Token JWT
app.config['SWAGGER'] = {
    'title': "API Prédiction Automobile",
    'uiversion': 3,
    'description': "Interface de prédiction des prix avec sécurité JWT",
    'version': "1.0.0",
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Entre: Bearer <ton_token>"
        }
    }
}
swagger = Swagger(app)

# Chargement de la Pipeline entière
modele = joblib.load('mon_ia_voitures_final.pkl')

# ================= JWT (Le Vigile) =================================
def generate_token(username):
    payload = {
        "user": username,
        "exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=2)
    }
    token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")
    return token

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        bearer = request.headers.get("Authorization", "")
        parts = bearer.split()

        if len(parts) == 2 and parts[0].lower() == "bearer":
            token = parts[1]

        if not token:
            return jsonify({"error": "Token manquant"}), 401

        try:
            jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expiré"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token invalide"}), 401

        return f(*args, **kwargs)
    return decorated

# ================= Endpoints =================================

@app.route('/')
def redirect_to_docs():
    return redirect(url_for('flasgger.apidocs'))

@app.route("/api/login", methods=["POST"])
def login():
    """
    Authentifie un utilisateur et renvoie un token JWT
    ---
    tags:
      - Sécurité
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "test@test.com"
            password:
              type: string
              example: "1234"
    responses:
      200:
        description: Token JWT généré avec succès
    """
    data = request.get_json()
    email = data.get("username")
    password = data.get("password")
 
    # Vérification dans la base SQLite de l'UI
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT password FROM users WHERE email = ?", (email,))
    user = cur.fetchone()
    conn.close()
 
    if user and check_password_hash(user[0], password):
        token = generate_token(email)
        return jsonify({"token": token})
 
    return jsonify({"error": "Identifiants invalides"}), 401

@app.route("/api/estimate", methods=['POST'])
@token_required # <--- L'API est maintenant protégée !
def estimate_api():
    """
    Prédiction du prix d'un véhicule (Nécessite un Token)
    ---
    tags:
      - Prédiction
    """
    input_data = request.get_json()
    df_input = pd.DataFrame([input_data])
    
    prediction = modele.predict(df_input)
    price = int(prediction[0])

    return jsonify({"price": price})

if __name__ == "__main__":
    app.run(port=5002, debug=True, use_reloader=False)