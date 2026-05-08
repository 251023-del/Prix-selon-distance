import pandas as pd
import mysql.connector

# ==============================
# 1. LIRE ET NETTOYER EXCEL
# ==============================
df = pd.read_excel("ville_distance.xlsx", index_col=0)

# supprimer lignes/colonnes totalement vides
df = df.dropna(how="all", axis=0)
df = df.dropna(how="all", axis=1)

# ==============================
# 2. CONNEXION MYSQL
# ==============================
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="transport_reservation"
)

cursor = conn.cursor()

# ==============================
# 3. EXTRAIRE VILLES PROPRES
# ==============================
villes = set(df.index).union(set(df.columns))

# ==============================
# 4. INSÉRER VILLES (SAFE)
# ==============================
for ville in villes:
    if pd.isna(ville):
        continue

    ville = str(ville).strip()

    if ville == "" or ville.lower() == "nan":
        continue

    cursor.execute("SELECT id_ville FROM villes WHERE nom=%s", (ville,))
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO villes (nom) VALUES (%s)", (ville,))

conn.commit()

# ==============================
# 5. RÉCUPÉRER MAPPING VILLES -> IDS
# ==============================
cursor.execute("SELECT id_ville, nom FROM villes")
mapping = {nom: id for id, nom in cursor.fetchall()}

# ==============================
# 6. TRANSFORMER MATRICE EN LISTE
# ==============================
data = []

for ville_dep in df.index:
    for ville_arr in df.columns:

        distance = df.loc[ville_dep, ville_arr]

        # ==============================
        # FILTRES DE SÉCURITÉ
        # ==============================
        if pd.isna(ville_dep) or pd.isna(ville_arr) or pd.isna(distance):
            continue

        ville_dep = str(ville_dep).strip()
        ville_arr = str(ville_arr).strip()

        if ville_dep == "" or ville_arr == "":
            continue

        if ville_dep.lower() == "nan" or ville_arr.lower() == "nan":
            continue

        if ville_dep not in mapping or ville_arr not in mapping:
            continue

        if ville_dep == ville_arr:
            continue

        # ==============================
        # AJOUT DONNÉE PROPRE
        # ==============================
        data.append((
            mapping[ville_dep],
            mapping[ville_arr],
            float(distance)
        ))

# ==============================
# 7. INSÉRER DISTANCES
# ==============================
sql = """
INSERT INTO distance (ville_dep_id, ville_arr_id, distance_km)
VALUES (%s, %s, %s)
"""

cursor.executemany(sql, data)
conn.commit()

# ==============================
# 8. FERMETURE
# ==============================
cursor.close()
conn.close()

print("✔ Import terminé avec succès (villes + distances propres)")