import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


#################################################### Importation du dataset et analyse rapide ##############################################################

df = pd.read_csv('Data\train.csv')
print("Valeurs manquantes", df.isnull().sum())
df2 = df.copy()

##################################################### Séparation + suppression de la colonne 'Name' -> en 'Marque' et 'Modele' ####################################################

df2[['Marque', 'Modele']] = df2['Name'].str.split(' ', n=1, expand=True)


##################################################### Convertion des colonnes 'Seats', 'Mileage', 'Engine', 'Power', 'Price' en numérique ####################################################

# Seats

df2['Seats'] = df2['Seats'].fillna(0).astype(int)

# Mileage

mask_cng = df2['Mileage'].astype(str).str.contains('km/kg')

df2['Mileage'] = df2['Mileage'].astype(str).str.replace(' km/kg', '').str.replace(' kmpl', '')
df2['Mileage'] = pd.to_numeric(df2['Mileage'], errors='coerce')

df2.loc[mask_cng, 'Mileage'] = df2.loc[mask_cng, 'Mileage'] / 1.4

# Engine 

df2['Engine'] = df2['Engine'].astype(str)
df2['Engine'] = df2['Engine'].str.replace(' CC', '', regex=False)
df2['Engine'] = pd.to_numeric(df2['Engine'], errors='coerce')

# Power

df2['Power'] = df2['Power'].astype(str)

df2['Power'] = df2['Power'].str.replace(' bhp', '', regex=False)
df2['Power'] = df2['Power'].str.replace('null', '', regex=False) # Sécurité en plus

df2['Power'] = pd.to_numeric(df2['Power'], errors='coerce')

# Price

df2['Price_EUR'] = df2['Price'] * 1100
df2['Price_EUR'] = df2['Price_EUR'].astype(int)
df2.drop(columns=['Price'], inplace=True)


#################################################### Suppression de la colonne 'New_Price' (beaucoup de valeurs manquantes) ####################################################

df2.drop(columns=['New_Price'], inplace=True)
print(df2.columns)

############################ Comble les NaN (dans Power, Engine et Mileage) par des valeurs similaires selon le Modele, la transmission et le type de carburant #####################

colonnes_a_reparer = ['Power', 'Engine', 'Mileage']

for col in colonnes_a_reparer:
    df2[col] = df2.groupby(['Modele', 'Transmission', 'Fuel_Type'])[col].transform(lambda x: x.ffill().bfill())

df2.dropna(inplace=True)


#################################################### Supprime les valeurs abberantes #################################################################################

colonnes_a_nettoyer = ['Price_EUR', 'Kilometers_Driven', 'Power']

for col in colonnes_a_nettoyer:
    limite_haute = df2[col].quantile(0.99)
    
    limite_basse = df2[col].quantile(0.01)
    
    df2 = df2[(df2[col] < limite_haute) & (df2[col] > limite_basse)]
