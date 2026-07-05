import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline  
from sklearn.impute import SimpleImputer 

print("📂 Chargement des données...")

# 1. CHARGEMENT
try:
    df = pd.read_csv(r"C:\Users\User\OneDrive\Documents\Github\Projet-Voiture-D-Occasion\Data\voitures_ia4.csv")
    df.dropna(inplace=True)
except FileNotFoundError:
    print("❌ ERREUR : Fichier introuvable.")
    raise

# 2. SÉPARATION DES DONNÉES (L'étape qui manquait !)
X = df.drop(columns=["Price_EUR"])
y = df["Price_EUR"] 

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)


# 3. CRÉATION DU PREPROCESSOR (Ton usine à données)
def create_preprocessor(X):
    # On détecte automatiquement qui est un chiffre et qui est du texte
    numeric_features = X.select_dtypes(include=[np.number]).columns.tolist()
    categorical_features = X.select_dtypes(exclude=[np.number]).columns.tolist()

    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocess = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features)
        ]
    )
    return preprocess


# 4. ENTRAÎNEMENT DU MODÈLE
def train_model(X_train, y_train, preprocessor):
    print("\n🤖 Entraînement du modèle XGBoost en cours...")
    
    # On colle le pré-traitement et le modèle (AVEC les parenthèses !)
    mon_pipeline = Pipeline(steps=[
        ("preprocess", preprocessor),
        ("model", XGBRegressor(n_estimators=100, random_state=42)) 
    ])

    # On entraîne le tout
    mon_pipeline.fit(X_train, y_train)
    print("✅ Modèle entraîné !")
    return mon_pipeline


# 5. ÉVALUATION
def evaluate_model(model, X_test, y_test, name="Modèle"):
    preds = model.predict(X_test)

    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2 = r2_score(y_test, preds)

    print(f"\n--- 🏆 Résultats pour {name} ---")
    print(f"MAE  : {mae:.0f} €")
    print(f"RMSE : {rmse:.0f} €")
    print(f"R^2  : {r2:.2%}")

    return preds


# 6. GRAPHIQUE
def plot_metrics(y_test, preds, name):
    plt.figure(figsize=(8, 5))
    plt.scatter(y_test, preds, alpha=0.5, color="purple", s=15)
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'k--', lw=2) # Ligne parfaite
    plt.title(f"{name} : Réel vs Prédit")
    plt.xlabel("Vrai Prix")
    plt.ylabel("Prix Prédit")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.show() 


# ==============================================================================
# 🚀 EXÉCUTION DU PROGRAMME (C'est ici qu'on appelle les fonctions !)
# ==============================================================================

# A. On crée l'usine
preprocessor = create_preprocessor(X_train)

# B. On entraîne
mon_modele_fini = train_model(X_train, y_train, preprocessor)

# C. On évalue
predictions = evaluate_model(mon_modele_fini, X_test, y_test, "XGBoost Automatique")

# D. On affiche
plot_metrics(y_test, predictions, "XGBoost")