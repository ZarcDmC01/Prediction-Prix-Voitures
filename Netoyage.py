import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# **Fichier propre**

# df = pd.read_csv('Data\train.csv')

class Cleaner():
    def __init__(self, df):
        print("Cleaner à bien été charger")
        print("Valeurs manquantes", df.isnull().sum())
    

    # df2 = df.copy()

    #**Séparation 'Name'**

    def Separation_Name(self, df2):
        df2[['Marque', 'Modele']] = df2['Name'].str.split(' ', n=1, expand=True)
        return df2

    # Affiche pour vérifier
    # print(df2.head())

    #**Suppression 'Name'**

    def Suppression_Name(self, df2):
        df2.drop(columns=['Name'], inplace=True)
        return df2

    #**Séparation des colonnes**

    def Separation_collonne(self, df2):
        colonnes_a_transformer = ['Fuel_Type', 'Transmission', 'Owner_Type'] 
        df2 = pd.get_dummies(df2, columns=colonnes_a_transformer, prefix_sep='_', dtype=int)
        return df2

    # **Convertir 'Seats'**
    def Convert_Seat(self, df2):
        df2['Seats'] = df2['Seats'].fillna(0).astype(int)
        return df2

    #**Convertir 'Mileage'**
    def Convert_Mileage(self, df2):

        # On cherche le texte "km/kg"
        mask_cng = df2['Mileage'].astype(str).str.contains('km/kg')

        # 2. On nettoie tout (comme le code du dessus)
        df2['Mileage'] = df2['Mileage'].astype(str).str.replace(' km/kg', '').str.replace(' kmpl', '')
        df2['Mileage'] = pd.to_numeric(df2['Mileage'], errors='coerce')

        # 3. On applique une correction SEULEMENT sur les lignes CNG
        # On divise par 1.4 pour "normaliser" (c'est une estimation brute)
        df2.loc[mask_cng, 'Mileage'] = df2.loc[mask_cng, 'Mileage'] / 1.4
        return df2

    #**Suppression 'New_Price'**
    def Suppr_New_Price(self, df2):
        df2.drop(columns=['New_Price'], inplace=True)
        print(df2.columns)
        return df2

    # **Convertire 'Price' en euros**
    def Convert_Price(self, df2):
        df2['Price_EUR'] = df2['Price'] * 1100
        df2['Price_EUR'] = df2['Price_EUR'].astype(int)
        df2.drop(columns=['Price'], inplace=True)
        return df2

    # **Convertir colonne 'Engine'**
    def Convert_Engine(self, df2):
        df2['Engine'] = df2['Engine'].astype(str)
        df2['Engine'] = df2['Engine'].str.replace(' CC', '', regex=False)
        df2['Engine'] = pd.to_numeric(df2['Engine'], errors='coerce')

        print(df2['Engine'].head())
        print(df2['Engine'].isnull().sum()) # Pour voir combien de lignes ont échoué
        return df2

    # **Convertir colonne 'Power'**

    def Convert_Power(self, df2):

        df2['Power'] = df2['Power'].astype(str)

        df2['Power'] = df2['Power'].str.replace(' bhp', '', regex=False)
        df2['Power'] = df2['Power'].str.replace('null', '', regex=False) # Sécurité en plus

        df2['Power'] = pd.to_numeric(df2['Power'], errors='coerce')

        mediane = df2['Power'].median()
        df2['Power'] = df2['Power'].fillna(mediane)

        df2['Power'] = df2['Power'].astype(int)

        print(df2['Power'].head())
        print("Type final :", df2['Power'].dtype)
        print(df2['Power'].isnull().sum()) # Pour voir combien de lignes ont échoué
        return df2

    # **Valeurs aberrantes**

    def Suppr_outlier(self, df2):

        df2 = df2[df2['Kilometers_Driven'] < 300000]
        df2 = df2[df2['Power'] < 300000]
        df2 = df2[df2['Price_EUR'] < 300000]


        colonnes_a_nettoyer = ['Price_EUR', 'Kilometers_Driven', 'Power']

        print(f"Taille avant nettoyage : {df2.shape[0]} lignes")

        for col in colonnes_a_nettoyer:
            limite_haute = df2[col].quantile(0.99)
            
            limite_basse = df2[col].quantile(0.01)
            df2 = df2[(df2[col] < limite_haute) & (df2[col] > limite_basse)]
            
            print(f"Colonne {col} nettoyée : on garde entre {int(limite_basse)} et {int(limite_haute)}")

        print(f"Taille après nettoyage : {df2.shape[0]} lignes")
        return df2

    # **Valeurs manquantes**

    def Miss_Value(self, df2):

        df2.dropna(inplace=True)
        print("Taille après nettoyage :", df2.shape)


        print("\nNombre de trous restants :")
        print(df2.isnull().sum().sum())
        return df2 

    # f'j'ai rajouté ca :
    def Suppr_Fuel_Type_Electric(self, df2):
        df2.drop(columns=['Fuel_Type_Electric'], inplace=True)
        return df2
    