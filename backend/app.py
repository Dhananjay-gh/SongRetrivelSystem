from flask import Flask, jsonify, request, render_template, redirect
from flask_cors import CORS
import mysql.connector
import os
import json
from dotenv import load_dotenv
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from ai_engine import generate_embedding

load_dotenv()

# IMPORTANT: templates & static are OUTSIDE backend
# Use absolute paths so templates/static are found regardless of CWD
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
app = Flask(
    __name__,
    template_folder=os.path.join(base_dir, 'templates'),
    static_folder=os.path.join(base_dir, 'static')
)

CORS(app)

# ---------------- DATABASE ----------------

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "song_db")
    )

# ---------------- BASIC API ----------------

@app.route('/')
def home():
    # redirect root to the frontend index page
    return redirect('/page')

# ---------------- PAGE ROUTES ----------------

@app.route('/page')
def index_page():
    return render_template("index.html")

@app.route('/home')
def home_page():
    return render_template("home.html")

@app.route('/login')
def login_page():
    return render_template("login.html")


@app.route('/register')
def register_page():
    return render_template("register.html")


@app.route('/admin/dashboard')
def admin_dashboard_page():
    return render_template("admin-dashboard.html")

@app.route('/admin/upload')
def admin_upload_page():
    return render_template("admin-upload.html")

@app.route('/demo')
def demo_page():
    return render_template("demo-search.html")

# ---------------- UPLOAD SONG ----------------

@app.route('/upload_song', methods=['POST'])
def upload_song():
    try:
        data = request.json
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO songs (title, movie, singer, genre, language) VALUES (%s,%s,%s,%s,%s)",
            (data['title'], data['movie'], data['singer'], data['genre'], data['language'])
        )
        song_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO lyrics (song_id, original_lyrics, romanized_lyrics) VALUES (%s,%s,%s)",
            (song_id, data['original_lyrics'], data['romanized_lyrics'])
        )

        context_text = ""
        for tag in data.get('context_tags', []):
            cursor.execute(
                "INSERT INTO song_context (song_id, context_tag, confidence) VALUES (%s,%s,%s)",
                (song_id, tag, 1.0)
            )
            context_text += tag + " "

        combined_text = f"{data['title']} {data['movie']} {data['genre']} {context_text*3} {data['original_lyrics']} {data['romanized_lyrics']}"
        vector = generate_embedding(combined_text)

        cursor.execute(
            "INSERT INTO embeddings (song_id, vector_data) VALUES (%s,%s)",
            (song_id, json.dumps(vector))
        )

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Song added successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------- SEARCH API ----------------

@app.route('/search', methods=['GET'])
def search_song():
    try:
        query = request.args.get('q')
        if not query:
            return jsonify({"error": "Query required"}), 400

        query_vector = generate_embedding(query)
        # fetch embeddings and metadata
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT s.song_id, s.title, s.movie, s.singer,
                   s.genre, s.language, e.vector_data
            FROM songs s
            JOIN embeddings e ON s.song_id = e.song_id
        """)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        vectors = []
        meta = []
        for r in rows:
            try:
                vec = json.loads(r['vector_data'])
            except Exception:
                continue
            # ensure vector is numeric list and matches query dim
            if not isinstance(vec, list) or len(vec) == 0:
                continue
            if len(query_vector) != len(vec):
                # skip incompatible embedding sizes
                continue
            vectors.append(vec)
            meta.append(r)

        if len(vectors) == 0:
            return jsonify([])

        # compute similarities
        try:
            sims = cosine_similarity(
                np.array(query_vector).reshape(1, -1),
                np.array(vectors)
            )[0]
        except Exception as e:
            return jsonify({"error": f"Similarity computation failed: {str(e)}"}), 500

        results = []
        for i, s in enumerate(sims):
            score_pct = round(float(s) * 100, 2)
            if score_pct >= 80:
                label = 'Excellent'
            elif score_pct >= 60:
                label = 'Good'
            elif score_pct >= 40:
                label = 'Fair'
            else:
                label = 'Low'

            results.append({
                "song_id": meta[i]['song_id'],
                "title": meta[i]['title'],
                "movie": meta[i]['movie'],
                "singer": meta[i]['singer'],
                "genre": meta[i]['genre'],
                "language": meta[i].get('language'),
                "match_score": score_pct,
                "confidence_label": label
            })

        results.sort(key=lambda x: x['match_score'], reverse=True)
        return jsonify(results[:5])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- ADMIN / MANAGEMENT API ----------------

@app.route('/songs', methods=['GET'])
def list_songs():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT song_id, title, movie, singer, genre, language, created_at FROM songs ORDER BY created_at DESC")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/delete_song/<int:song_id>', methods=['DELETE'])
def delete_song(song_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM songs WHERE song_id = %s", (song_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Song deleted"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------- RUN ----------------

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)
