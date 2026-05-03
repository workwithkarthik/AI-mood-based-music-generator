from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import secrets

app = Flask(__name__)
CORS(app)

DB = "users.db"
tokens = {}

def init_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

init_db()

def valid_token(token):
    return token in tokens

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    if not name or not email or not password:
        return jsonify({"success": False, "message": "All fields required"}), 400

    if len(password) < 6:
        return jsonify({"success": False, "message": "Password must be minimum 6 characters"}), 400

    hashed = generate_password_hash(password)

    try:
        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                    (name, email, hashed))
        con.commit()
        con.close()
        return jsonify({"success": True, "message": "Account created successfully"})
    except:
        return jsonify({"success": False, "message": "Email already registered"}), 400

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT id,name,email,password FROM users WHERE email=?", (email,))
    user = cur.fetchone()
    con.close()

    if user and check_password_hash(user[3], password):
        token = secrets.token_hex(32)
        tokens[token] = {
            "id": user[0],
            "name": user[1],
            "email": user[2]
        }

        return jsonify({
            "success": True,
            "message": "Login successful",
            "token": token,
            "name": user[1]
        })

    return jsonify({"success": False, "message": "Invalid email or password"}), 401

@app.route("/verify", methods=["POST"])
def verify():
    token = request.json.get("token")

    if valid_token(token):
        return jsonify({"success": True})

    return jsonify({"success": False, "message": "Unauthorized"}), 401

@app.route("/logout", methods=["POST"])
def logout():
    token = request.json.get("token")

    if token in tokens:
        del tokens[token]

    return jsonify({"success": True, "message": "Logged out"})

@app.route("/songs", methods=["POST"])
def songs():
    data = request.json
    token = data.get("token")
    language = data.get("language")
    mood = data.get("mood")

    if not valid_token(token):
        return jsonify({"success": False, "message": "Unauthorized user"}), 401

    song_list = generate_songs(language, mood)

    return jsonify({
        "success": True,
        "language": language,
        "mood": mood,
        "total": len(song_list),
        "songs": song_list
    })

def generate_songs(language, mood):
    banks = {
        "Tamil": [
            "Vaathi Coming", "Arabic Kuthu", "Appadi Podu", "Naa Ready", "Hukum",
            "Ranjithame", "Selfie Pulla", "Aaluma Doluma", "Badass", "Vikram Title Track",
            "Vaseegara", "Munbe Vaa", "New York Nagaram", "Kanave Kanave", "Po Nee Po",
            "Anbil Avan", "Nenjukkul Peidhidum", "Thalli Pogathey", "The Life of Ram", "Aaromale"
        ],
        "English": [
            "Happy Pharrell Williams", "Believer Imagine Dragons", "Perfect Ed Sheeran",
            "Shape of You", "Thunder Imagine Dragons", "Let Her Go", "Sugar Maroon 5",
            "Memories Maroon 5", "Fix You Coldplay", "Counting Stars",
            "On Top Of The World", "Lovely Billie Eilish", "Yellow Coldplay",
            "Photograph Ed Sheeran", "Radioactive", "Night Changes", "Stay With Me",
            "Someone Like You", "Levitating", "Hall of Fame"
        ],
        "Telugu": [
            "Butta Bomma", "Ramuloo Ramulaa", "Naatu Naatu", "Pushpa BGM", "Inkem Inkem",
            "Samajavaragamana", "Saami Saami", "Dosti RRR", "Boss Party", "Seeti Maar",
            "Mind Block", "Oo Antava", "Adiga Adiga", "Undiporaadhey", "Priyathama",
            "Nee Kannu Neeli Samudram", "Choosi Chudangane", "Vachindamma",
            "Daakko Daakko Meka", "Hungry Cheetah"
        ],
        "Malayalam": [
            "Jimikki Kammal", "Malare", "Aaradhike", "Pavizha Mazha", "Lucifer BGM",
            "Kudukku", "Uyiril Thodum", "Parayuvaan", "RDX BGM", "Aavesham BGM",
            "Cherathukal", "Akale", "Jeevamshamayi", "Thaniye", "Manikya Malaraya",
            "Pistah", "Minnal Murali BGM", "Bheeshma Parvam BGM", "Kurup BGM", "Aaro Nenjil"
        ],
        "Kannada": [
            "KGF BGM", "Ra Ra Rakkamma", "Belageddu", "Karabuu", "Singara Siriye",
            "Anisuthide", "Salam Rocky Bhai", "3 Peg", "Open The Bottle", "Dwapara",
            "Ninna Saniha", "Mungaru Male", "Neene Neene", "Ondu Malebillu",
            "KGF Monster Song", "Vikrant Rona BGM", "Pogaru BGM", "Yuvarathnaa BGM",
            "Roberrt BGM", "James BGM"
        ],
        "Hindi": [
            "Kala Chashma", "Channa Mereya", "Kesariya", "Malhari", "Tum Hi Ho",
            "Badtameez Dil", "Apna Time Aayega", "Raabta", "Ghungroo", "Zinda",
            "Agar Tum Saath Ho", "Kabira", "London Thumakda", "Gallan Goodiyaan",
            "Sultan Title Song", "Dangal", "Shayad", "Hawayein", "Ranjha", "Ilahi"
        ],
        "Marathi": [
            "Zingaat", "Apsara Aali", "Mauli Mauli", "Saavar Re Mana", "Wajle Ki Bara",
            "Shantabai", "Dolby Walya", "Sairat BGM", "Kadhi Tu", "Bring It On",
            "Tik Tik Vajate", "Man Udhan Varyache", "Jiv Rangala", "Olya Sanj Veli",
            "Lai Bhaari BGM", "Pawankhind BGM", "Farzand BGM", "Gaarva",
            "Tula Japnar Aahe", "Hi Poli Saajuk"
        ],
        "Punjabi": [
            "Brown Munde", "Excuses", "Lover", "Qismat", "295",
            "Bijlee Bijlee", "So High", "Mann Bharrya", "Proper Patola", "Laung Laachi",
            "Khaab", "Do You Know", "Suit Suit", "High Rated Gabru", "Morni Banke",
            "Filhall", "Sakhiyaan", "Same Beef", "Bambiha Bole", "Moosedrilla"
        ]
    }

    mood_message = {
        "Happy": "This energetic song is better for your happy mood.",
        "Sad": "This emotional song is better for your sad mood.",
        "Calm": "This peaceful song is better for your calm mood.",
        "Angry": "This powerful song is better for your angry mood."
    }

    base = banks.get(language, banks["English"])
    songs = []

    for mix in range(8):  # 20 songs × 8 = 160 songs
        for song in base:
            songs.append({
                "title": f"{song} - Mix {mix + 1}",
                "language": language,
                "mood": mood,
                "status": "Best Suggested",
                "suggestion": mood_message.get(mood, "This song is better for your mood."),
                "url": f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}+{language}+song"
            })

    return songs

if __name__ == "__main__":
    app.run(debug=True, port=5000)