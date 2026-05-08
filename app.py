from flask import Flask, render_template, request, jsonify
import pandas as pd
import math
import pymysql
from datetime import date
from itertools import combinations

app = Flask(__name__)

# ── Configuration MySQL ────────────────────────────────────────────────────
DB_CONFIG = {
    "host":        "localhost",
    "user":        "root",
    "password":    "",
    "database":    "transport_reservation",
    "charset":     "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}

def get_db():
    return pymysql.connect(**DB_CONFIG)

# ── Chargement des distances depuis l'Excel ────────────────────────────────
df = pd.read_excel("ville_distance.xlsx", sheet_name="distances")
cities     = list(df.columns[2:])
row_cities = list(df.iloc[1:, 0])

distance_map = {}
for i, row_city in enumerate(row_cities):
    for j, col_city in enumerate(cities):
        val = df.iloc[i + 1, j + 2]
        try:
            d = float(val)
            if not math.isnan(d):
                distance_map[(row_city, col_city)] = round(d, 2)
                distance_map[(col_city, row_city)] = round(d, 2)
        except (TypeError, ValueError):
            pass

# ── Tarif fixe ────────────────────────────────────────────────────────────
PRICE_PER_KM = 18

def calculate_price(distance_km):
    price = round(distance_km * PRICE_PER_KM)
    return price, f"{PRICE_PER_KM} MRU/km"


# ── Synchronisation des villes Excel → table villes ───────────────────────
def init_villes():
    try:
        conn = get_db()
        with conn.cursor() as cur:
            for city in cities:
                cur.execute("INSERT IGNORE INTO villes (nom) VALUES (%s)", (city,))
        conn.commit()
        conn.close()
        print(f"✅ {len(cities)} villes synchronisées avec la DB.")
    except Exception as e:
        print(f"⚠️  Connexion DB impossible au démarrage : {e}")


# ── Charger les noms arabes depuis la DB ──────────────────────────────────
def get_cities_with_arabic():
    sorted_cities = sorted([c for c in cities if not pd.isna(c)], key=lambda x: x.lower())
    city_ar = {}
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT nom, nom_ar FROM villes WHERE nom_ar IS NOT NULL")
            for row in cur.fetchall():
                city_ar[row['nom'].lower()] = row['nom_ar']
        conn.close()
    except Exception as e:
        print(f"⚠️  Erreur chargement noms arabes : {e}")
    return sorted_cities, city_ar


# ── Helpers DB ────────────────────────────────────────────────────────────
def get_ville_id(cur, nom):
    cur.execute("SELECT id_ville FROM villes WHERE nom = %s", (nom,))
    row = cur.fetchone()
    return row["id_ville"] if row else None


def get_or_create_trajet(cur, id_depart, id_arrivee, prix, distance_km):
    today = date.today().isoformat()
    cur.execute("""
        SELECT id_trajet FROM trajets
        WHERE id_ville_depart  = %s
          AND id_ville_arrivee = %s
          AND date_trajet      = %s
        LIMIT 1
    """, (id_depart, id_arrivee, today))
    row = cur.fetchone()
    if row:
        return row["id_trajet"], False
    cur.execute("""
        INSERT INTO trajets
            (id_agence, id_bus, id_ville_depart, id_ville_arrivee,
             date_trajet, periode, prix, distance_km)
        VALUES (1, 1, %s, %s, %s, 'matin', %s, %s)
    """, (id_depart, id_arrivee, today, prix, distance_km))
    return cur.lastrowid, True


# ── Interpolation linéaire du prix/km ─────────────────────────────────────
def interpolate_prix_per_km(samples):
    """
    samples : liste de dict {ville_dep, ville_arr, prix_fixe}
    Retourne le prix_per_km moyen pondéré par distance.
    Logique : pour chaque couple (dep, arr) fourni, on calcule prix/km,
    puis on fait la moyenne pondérée. On applique ce tarif à toutes
    les combinaisons de villes connues.
    """
    rates = []
    for s in samples:
        dep, arr, prix = s['ville_dep'], s['ville_arr'], s['prix_fixe']
        dist = distance_map.get((dep, arr)) or distance_map.get((arr, dep))
        if dist and dist > 0:
            rates.append(prix / dist)

    if not rates:
        return PRICE_PER_KM  # fallback

    # Moyenne simple des taux prix/km
    return sum(rates) / len(rates)


# ── Pas besoin de créer trajet_prix : elle existe déjà ───────────────────
# Structure réelle :
#   id_tp            INT AUTO_INCREMENT PRIMARY KEY
#   id_ville_depart  INT NOT NULL  FK → trajet(id_ville_depart)
#   id_ville_arrivee INT NOT NULL  FK → trajet(id_ville_arrivee)
#   distance_km      DECIMAL(10,2) FK → distance(distance_km)
#   prix             DECIMAL(10,2)
def ensure_trajet_prix_table(cur):
    # La table existe déjà — on s'assure juste que l'index UNIQUE est présent
    # pour que l'UPSERT (ON DUPLICATE KEY) fonctionne correctement.
    try:
        cur.execute("""
            ALTER TABLE trajet_prix
            ADD UNIQUE KEY uq_trajet_prix (id_ville_depart, id_ville_arrivee)
        """)
    except Exception:
        pass  # L'index existe déjà, on ignore l'erreur


# ══════════════════════════════════════════════════════════════════════════
#  ROUTES FLASK
# ══════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    sorted_cities, city_ar = get_cities_with_arabic()
    return render_template("index.html", cities=sorted_cities, city_ar=city_ar)


@app.route("/api/price", methods=["POST"])
def get_price():
    data   = request.get_json()
    city_a = data.get("from")
    city_b = data.get("to")

    if city_a == city_b:
        return jsonify({"error": "Veuillez choisir deux villes différentes."}), 400

    dist = distance_map.get((city_a, city_b))
    if dist is None:
        return jsonify({"error": "Distance introuvable pour ces deux villes."}), 404

    price, label = calculate_price(dist)

    result = {
        "from":         city_a,
        "to":           city_b,
        "distance":     dist,
        "price":        price,
        "tier":         label,
        "price_per_km": round(price / dist, 1) if dist > 0 else 0,
        "db_status":    "non connecté"
    }

    try:
        conn = get_db()
        with conn.cursor() as cur:
            id_dep = get_ville_id(cur, city_a)
            id_arr = get_ville_id(cur, city_b)
            if id_dep and id_arr:
                trajet_id, created = get_or_create_trajet(cur, id_dep, id_arr, price, dist)
                conn.commit()
                result["db_status"] = "créé" if created else "existant"
                result["id_trajet"] = trajet_id
            else:
                result["db_status"] = "villes non trouvées en DB"
        conn.close()
    except Exception as e:
        result["db_status"] = f"erreur DB : {str(e)}"

    return jsonify(result)


@app.route("/api/trajets", methods=["GET"])
def list_trajets():
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("""
                SELECT t.id_trajet, vd.nom AS ville_depart, va.nom AS ville_arrivee,
                       t.distance_km, t.prix, t.date_trajet, t.periode
                FROM trajets t
                JOIN villes vd ON vd.id_ville = t.id_ville_depart
                JOIN villes va ON va.id_ville = t.id_ville_arrivee
                ORDER BY t.date_trajet DESC, t.id_trajet DESC
                LIMIT 50
            """)
            rows = cur.fetchall()
        conn.close()
        for r in rows:
            if hasattr(r.get("date_trajet"), "isoformat"):
                r["date_trajet"] = r["date_trajet"].isoformat()
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── NOUVELLE ROUTE : Mise à jour des prix par interpolation ───────────────
@app.route("/api/update-prix", methods=["POST"])
def update_prix():
    """
    Reçoit une liste de trajets avec prix fixes :
    [{"ville_dep": "Nouakchott", "ville_arr": "Nouadhibou", "prix_fixe": 900}, ...]
    Calcule le prix/km interpolé et fait un UPSERT dans trajet_prix
    pour toutes les combinaisons de villes connues.
    """
    data = request.get_json()
    samples = data.get("samples", [])

    if not samples:
        return jsonify({"error": "Aucun trajet fourni."}), 400

    # 1. Calculer le taux prix/km par interpolation linéaire
    prix_per_km = interpolate_prix_per_km(samples)

    # 2. Construire toutes les combinaisons possibles
    all_cities_in_db = []
    inserts = []
    nb_upserted = 0

    try:
        conn = get_db()
        with conn.cursor() as cur:

            # Créer la table si besoin
            ensure_trajet_prix_table(cur)

            # Récupérer toutes les villes de la DB
            cur.execute("SELECT id_ville, nom FROM villes ORDER BY nom")
            all_cities_in_db = cur.fetchall()
            city_id_map = {r["nom"]: r["id_ville"] for r in all_cities_in_db}

            # Pour chaque paire de villes, calculer le prix interpolé
            city_names = list(city_id_map.keys())
            for dep, arr in combinations(city_names, 2):
                dist = distance_map.get((dep, arr)) or distance_map.get((arr, dep))
                if not dist:
                    continue

                id_dep = city_id_map[dep]
                id_arr = city_id_map[arr]

                # Vérifier si ce couple est dans les samples (prix fixe)
                prix = None
                for s in samples:
                    if (s["ville_dep"] == dep and s["ville_arr"] == arr) or \
                       (s["ville_dep"] == arr and s["ville_arr"] == dep):
                        prix = float(s["prix_fixe"])
                        break

                # Sinon, interpolation
                if prix is None:
                    prix = round(dist * prix_per_km, 2)

                inserts.append((id_dep, id_arr, prix, dist))

            # UPSERT dans trajet_prix
            # Colonnes réelles : id_ville_depart, id_ville_arrivee, distance_km, prix
            for id_dep, id_arr, prix, dist in inserts:
                cur.execute("""
                    INSERT INTO trajet_prix (id_ville_depart, id_ville_arrivee, distance_km, prix)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        prix        = VALUES(prix),
                        distance_km = VALUES(distance_km)
                """, (id_dep, id_arr, dist, prix))
                nb_upserted += 1

            conn.commit()

            # Récupérer les 50 premiers pour l'affichage
            cur.execute("""
                SELECT vd.nom AS ville_dep, va.nom AS ville_arr,
                       tp.prix, tp.distance_km
                FROM trajet_prix tp
                JOIN villes vd ON vd.id_ville = tp.id_ville_depart
                JOIN villes va ON va.id_ville = tp.id_ville_arrivee
                ORDER BY vd.nom ASC, va.nom ASC
                LIMIT 50
            """)
            preview = cur.fetchall()

            # Compter les villes réelles
            cur.execute("SELECT COUNT(*) as total FROM villes")
            nb_villes_real = cur.fetchone()["total"]

        conn.close()

        return jsonify({
            "success":      True,
            "prix_per_km":  round(prix_per_km, 4),
            "nb_upserted":  nb_upserted,
            "nb_villes":    nb_villes_real,
            "preview":      preview
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── ROUTE : Lire la table trajet_prix ─────────────────────────────────────
@app.route("/api/trajet-prix", methods=["GET"])
def get_trajet_prix():
    try:
        conn = get_db()
        with conn.cursor() as cur:
            ensure_trajet_prix_table(cur)
            cur.execute("""
                SELECT vd.nom AS ville_dep, va.nom AS ville_arr,
                       tp.prix, tp.distance_km
                FROM trajet_prix tp
                JOIN villes vd ON vd.id_ville = tp.id_ville_depart
                JOIN villes va ON va.id_ville = tp.id_ville_arrivee
                ORDER BY tp.prix ASC
                LIMIT 100
            """)
            rows = cur.fetchall()
        conn.close()
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/dashboard", methods=["GET"])
def dashboard_stats():
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COUNT(DISTINCT ville_nom) as total FROM (
                    SELECT vd.nom as ville_nom
                    FROM (SELECT * FROM trajets ORDER BY date_trajet DESC, id_trajet DESC LIMIT 50) t
                    JOIN villes vd ON vd.id_ville = t.id_ville_depart
                    UNION
                    SELECT va.nom as ville_nom
                    FROM (SELECT * FROM trajets ORDER BY date_trajet DESC, id_trajet DESC LIMIT 50) t
                    JOIN villes va ON va.id_ville = t.id_ville_arrivee
                ) as toutes_villes
            """)
            row = cur.fetchone()
            nb_villes = row["total"] if row and row["total"] else 0

            cur.execute("""
                SELECT COUNT(*) as nb,
                       ROUND(AVG(prix), 0) as avg_prix,
                       ROUND(AVG(distance_km), 0) as avg_dist,
                       ROUND(AVG(prix / distance_km), 1) as avg_pkm
                FROM (
                    SELECT prix, distance_km FROM trajets
                    WHERE prix > 0 AND distance_km > 0
                    ORDER BY date_trajet DESC, id_trajet DESC LIMIT 50
                ) as sub
            """)
            row = cur.fetchone()
            nb_trajets   = row["nb"]       if row else 0
            avg_prix     = row["avg_prix"] if row and row["avg_prix"] else 0
            avg_dist     = row["avg_dist"] if row and row["avg_dist"] else 0
            avg_pkm      = row["avg_pkm"]  if row and row["avg_pkm"]  else 0

            cur.execute("""
                SELECT COUNT(*) as total FROM (
                    SELECT date_trajet FROM trajets
                    ORDER BY date_trajet DESC, id_trajet DESC LIMIT 50
                ) as sub
                WHERE MONTH(sub.date_trajet) = MONTH(CURDATE())
                AND YEAR(sub.date_trajet) = YEAR(CURDATE())
            """)
            trajets_mois = cur.fetchone()["total"]

            cur.execute("""
                SELECT vd.nom as depart, va.nom as arrivee,
                       COUNT(*) as nb, ROUND(AVG(t.prix),0) as prix_moy
                FROM trajets t
                JOIN villes vd ON vd.id_ville = t.id_ville_depart
                JOIN villes va ON va.id_ville = t.id_ville_arrivee
                GROUP BY t.id_ville_depart, t.id_ville_arrivee
                ORDER BY nb DESC LIMIT 5
            """)
            top_trajets = cur.fetchall()

            cur.execute("SELECT periode, COUNT(*) as nb FROM trajets GROUP BY periode")
            periodes = {r["periode"]: r["nb"] for r in cur.fetchall()}

            cur.execute("""
                SELECT DATE_FORMAT(date_trajet, '%Y-%m') as mois, COUNT(*) as nb
                FROM trajets
                WHERE date_trajet >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
                GROUP BY mois ORDER BY mois
            """)
            evolution = cur.fetchall()

        conn.close()
        return jsonify({
            "nb_villes":    nb_villes,
            "nb_trajets":   nb_trajets,
            "trajets_mois": trajets_mois,
            "avg_pkm":      float(avg_pkm),
            "avg_prix":     float(avg_prix),
            "avg_dist":     float(avg_dist),
            "top_trajets":  top_trajets,
            "periodes":     periodes,
            "evolution":    evolution
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    init_villes()
    app.run(debug=True, port=5000)