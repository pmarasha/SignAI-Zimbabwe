
from flask import Flask, render_template_string, request
import json
import os

from progress_db import initialize_database, mark_as_learned, get_learned_words

initialize_database()
app = Flask(__name__)

# =========================================================
# SIGN DICTIONARY
# =========================================================

DICTIONARY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "sign_dictionary",
    "dictionary.json"
)

def load_dictionary():
    try:
        with open(DICTIONARY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

DICTIONARY_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sign Dictionary | SignAI Zimbabwe</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    font-family: "Segoe UI", Arial, sans-serif;
    background: #f2f6ff;
    color: #142449;
}
header {
    padding: 22px 7%;
    background: #101e45;
    color: white;
    font-size: 22px;
    font-weight: bold;
}
header span { color: #55a1ff; }
main {
    max-width: 1100px;
    margin: 45px auto;
    padding: 20px;
}
.intro {
    margin-bottom: 30px;
}
.intro h1 {
    font-size: 36px;
    margin-bottom: 12px;
}
.intro p {
    color: #64728b;
    line-height: 1.7;
}
.search {
    display: flex;
    gap: 12px;
    margin: 25px 0;
}
.search input {
    flex: 1;
    min-width: 0;
    padding: 15px;
    border: 1px solid #ccd7e8;
    border-radius: 10px;
    font-size: 16px;
}
.search button {
    background: #2864e8;
    color: white;
    border: 0;
    padding: 15px 24px;
    border-radius: 10px;
    font-weight: bold;
    cursor: pointer;
}
.grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}
.card {
    background: white;
    border: 1px solid #e0e7f2;
    border-radius: 15px;
    padding: 25px;
    box-shadow: 0 8px 25px #14244908;
}
.card h2 {
    color: #2864e8;
    margin-top: 0;
}
.category {
    font-size: 12px;
    font-weight: bold;
    color: #64728b;
    text-transform: uppercase;
}
.status {
    margin-top: 20px;
    padding: 12px;
    background: #fff7df;
    color: #805b00;
    border-radius: 8px;
    font-size: 12px;
    line-height: 1.5;
}
.back {
    display: inline-block;
    margin-top: 30px;
    color: #2864e8;
    text-decoration: none;
    font-weight: bold;
}
.empty {
    background: white;
    padding: 25px;
    border-radius: 12px;
}
@media(max-width: 800px) {
    .grid { grid-template-columns: repeat(2, 1fr); }
}
@media(max-width: 550px) {
    .grid { grid-template-columns: 1fr; }
    .search { flex-direction: column; }
    .intro h1 { font-size: 28px; }
}
</style>
</head>
<body>
<header>SignAI <span>Zimbabwe</span></header>
<main>
    <div class="intro">
        <div style="color:#2864e8;font-weight:bold;letter-spacing:2px;">
            LEARNING AND COMMUNICATION
        </div>
        <h1>Sign Dictionary</h1>
        <p>
            Explore vocabulary entries and meanings.
            Verified Zimbabwean Sign Language visual resources
            will be added as they are collected and validated.
        </p>
    </div>

    <form class="search" method="GET">
        <input type="text" name="q" value="{{ query }}"
               placeholder="Search a word or category...">
        <button type="submit">Search Dictionary</button>
<a href="/progress" class="btn" style="display:inline-block; text-decoration:none; padding:14px 22px; background:#2563eb; color:white; border-radius:10px; font-weight:bold;">Learner Progress</a>
    </form>

    
<div class="grid">
    {% for item in entries %}
        <div class="card">
            <div class="category">{{ item.category }}</div>
            <h2>{{ item.word }}</h2>
            <p>{{ item.description }}</p>

            <div class="status">{{ item.status }}</div>

            <a href="{{ url_for('learn_sign', word=item.word) }}"
               class="btn"
               style="display:inline-block; margin-top:15px; text-decoration:none;">
                View Sign &amp; Learn →
            </a>
        </div>
    {% else %}
        <div class="empty">
            No matching entries found. Try another search.
        </div>
    {% endfor %}
</div>

    <a class="back" href="/">← Back to SignAI Home</a>
</main>
</body>
</html>
"""

# =========================================================
# SIGN AI ZIMBABWE - HOMEPAGE
# =========================================================

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SignAI Zimbabwe | AI for Inclusive Communication</title>

<style>
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: "Segoe UI", Arial, sans-serif;
    background: #f5f8ff;
    color: #152342;
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 7%;
    background: white;
    box-shadow: 0 3px 15px #0b163010;
}

.logo {
    font-size: 23px;
    font-weight: 800;
    color: #142449;
}

.logo span {
    color: #2864e8;
}

nav a {
    text-decoration: none;
    color: #52617c;
    margin-left: 25px;
    font-weight: 600;
}

nav a:hover {
    color: #2864e8;
}

.btn {
    display: inline-block;
    padding: 13px 23px;
    background: #2864e8;
    color: white;
    text-decoration: none;
    border-radius: 9px;
    font-weight: 700;
    border: none;
    cursor: pointer;
}

.btn:hover {
    background: #1749b7;
}

.hero {
    padding: 85px 7%;
    display: grid;
    grid-template-columns: 1.2fr 0.8fr;
    gap: 40px;
    align-items: center;
    background: linear-gradient(120deg, #edf3ff, #e2f8ff);
}

.tag {
    color: #2864e8;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero h1 {
    font-size: clamp(38px, 5vw, 60px);
    line-height: 1.15;
    margin: 22px 0;
    color: #102044;
}

.hero h1 span {
    color: #2864e8;
}

.hero p {
    color: #64728b;
    font-size: 17px;
    line-height: 1.8;
    max-width: 600px;
}

.actions {
    display: flex;
    gap: 15px;
    margin-top: 30px;
    flex-wrap: wrap;
}

.btn-outline {
    display: inline-block;
    padding: 13px 23px;
    border: 1px solid #bdcbe1;
    color: #152342;
    text-decoration: none;
    border-radius: 9px;
    font-weight: 700;
    background: white;
}

.visual {
    min-height: 330px;
    display: flex;
    justify-content: center;
    align-items: center;
    position: relative;
}

.circle {
    width: 270px;
    height: 270px;
    border-radius: 50%;
    background: linear-gradient(145deg, #3479f5, #101e45);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    color: white;
    box-shadow: 0 25px 60px #2864e850;
}

.hand {
    font-size: 95px;
}

.circle h2 {
    margin-top: 10px;
    font-size: 18px;
    letter-spacing: 3px;
}

.float {
    position: absolute;
    background: white;
    padding: 15px 20px;
    border-radius: 12px;
    box-shadow: 0 10px 30px #0b163020;
    font-weight: 700;
}

.float.top {
    top: 20px;
    right: 0;
}

.float.bottom {
    bottom: 20px;
    left: 0;
}

.features {
    padding: 75px 7%;
    background: white;
}

.heading {
    text-align: center;
    margin-bottom: 45px;
}

.heading h2 {
    font-size: 35px;
    margin: 15px 0;
}

.heading p {
    color: #64728b;
}

.grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 22px;
}

.card {
    border: 1px solid #e0e7f2;
    border-radius: 16px;
    padding: 27px;
    transition: .25s;
    background: white;
    text-decoration: none;
    color: inherit;
    display: block;
}

.card:hover {
    transform: translateY(-6px);
    box-shadow: 0 15px 35px #14244912;
    border-color: #9bb8fa;
}

.card.clickable {
    cursor: pointer;
}

.icon {
    font-size: 35px;
    margin-bottom: 20px;
}

.card h3 {
    margin-bottom: 12px;
}

.card p {
    color: #64728b;
    font-size: 14px;
    line-height: 1.7;
    margin-bottom: 20px;
}

.status {
    color: #2864e8;
    font-size: 12px;
    font-weight: 800;
}

.about {
    text-align: center;
    padding: 75px 7%;
    background: #edf3ff;
}

.about h2 {
    font-size: 35px;
    margin: 20px 0;
}

.about p {
    max-width: 700px;
    margin: auto;
    color: #64728b;
    line-height: 1.8;
}

footer {
    background: #101e45;
    color: #cbd5e1;
    padding: 35px 7%;
    text-align: center;
}

footer .logo {
    color: white;
    margin-bottom: 12px;
}

footer p {
    margin: 12px 0;
}

footer small {
    color: #94a3b8;
}

.tool-page {
    min-height: 80vh;
    padding: 60px 20px;
    background: linear-gradient(120deg, #edf3ff, #e2f8ff);
}

.tool-container {
    max-width: 850px;
    margin: auto;
}

.tool-panel {
    background: white;
    padding: 40px;
    border-radius: 18px;
    box-shadow: 0 15px 45px #14244912;
}

.tool-panel h1 {
    font-size: 36px;
    margin: 18px 0;
    color: #102044;
}

.tool-panel p {
    color: #64728b;
    line-height: 1.7;
}

textarea {
    width: 100%;
    min-height: 150px;
    padding: 18px;
    border: 1px solid #ccd7e8;
    border-radius: 12px;
    font: 16px "Segoe UI", Arial, sans-serif;
    resize: vertical;
    margin-top: 25px;
}

textarea:focus {
    outline: 2px solid #2864e8;
    border-color: #2864e8;
}

.result {
    margin-top: 25px;
    padding: 22px;
    background: #edf3ff;
    border-radius: 12px;
    line-height: 1.7;
}

.back {
    display: inline-block;
    margin-top: 25px;
    color: #2864e8;
    text-decoration: none;
    font-weight: bold;
}

@media(max-width: 900px) {
    .hero {
        grid-template-columns: 1fr;
        text-align: center;
    }

    .hero p {
        margin: auto;
    }

    .actions {
        justify-content: center;
    }

    .grid {
        grid-template-columns: repeat(2, 1fr);
    }

    nav {
        display: none;
    }
}

@media(max-width: 550px) {
    .hero, .features, .about {
        padding: 50px 5%;
    }

    .grid {
        grid-template-columns: 1fr;
    }

    .circle {
        width: 220px;
        height: 220px;
    }

    .hand {
        font-size: 75px;
    }

    header {
        padding: 18px 5%;
    }

    .logo {
        font-size: 18px;
    }

    .tool-panel {
        padding: 25px;
    }

    .tool-panel h1 {
        font-size: 28px;
    }
}
</style>
</head>

<body>

<header>
    <div class="logo">SignAI <span>Zimbabwe</span></div>

    <nav>
        <a href="/">Home</a>
        <a href="/#features">Our Features</a>
        <a href="/#about">About</a>
    </nav>

    <a href="/#features" class="btn">Get Started</a>
</header>

<section class="hero" id="home">

    <div>
        <div class="tag">
            ARTIFICIAL INTELLIGENCE • INCLUSION • COMMUNICATION
        </div>

        <h1>
            Bridging Communication.<br>
            <span>Empowering Everyone.</span>
        </h1>

        <p>
            SignAI Zimbabwe is an AI-powered initiative designed to
            support Zimbabwean Sign Language communication, learning
            and accessibility. We are building technology to bring
            people closer together.
        </p>

        <div class="actions">
            <a href="/#features" class="btn">Explore SignAI</a>
            <a href="/#about" class="btn-outline">Discover Our Vision</a>
        </div>
    </div>

    <div class="visual">
        <div class="circle">
            <div class="hand">🤟</div>
            <h2>SIGN LANGUAGE</h2>
            <h2>MEETS AI</h2>
        </div>

        <div class="float top">AI-Powered Learning</div>
        <div class="float bottom">Accessible Communication</div>
    </div>

</section>

<section style="padding:60px 20px; text-align:center; background:#edf3ff;">

    <div style="max-width:850px; margin:0 auto;">

        <div style="color:#2864e8; font-size:12px; font-weight:800; letter-spacing:2px; margin-bottom:12px;">
            MEET THE VOICE OF SIGNAI
        </div>

        <h2 style="font-size:32px; color:#173e73; margin-bottom:22px;">
            A Personal Welcome   </h2>

        <p style="font-size:16px; line-height:1.8; color:#243858; margin-bottom:20px;">
            Hello, and welcome to SignAI Zimbabwe.
            Join us as we use artificial intelligence and innovation to help
            build a more inclusive world through communication.
        </p>

        <div style="max-width:650px; margin:0 auto; padding:20px; background:white; border-radius:18px; box-shadow:0 12px 35px #14244918;">

            <audio controls style="width:100%; display:block;">
                <source src="{{ url_for('static', filename='audio/pauline_voice.mp3') }}" type="audio/mpeg">
                Your browser does not support audio playback.
            </audio>

        </div>

        <p style="margin-top:22px; color:#64728b;">
            Founder's Welcome | SignAI Zimbabwe
        </p>

    </div>

</section>

<section class="features" id="features">

    <div class="heading">
        <div class="tag">OUR PLATFORM</div>
        <h2>Communication Without Barriers</h2>
        <p>Discover the intelligent tools we are developing.</p>
    </div>

    <div class="grid">

        <a href="/text-to-sign" class="card clickable">
            <div class="icon">✍️</div>
            <h3>Text to Sign</h3>
            <p>Explore written words and phrases through sign language resources.</p>
            <div class="status">Open Text to Sign →</div>
        </a>

        <a href="/speech-to-sign" class="card clickable">
            <div class="icon">🎙️</div>
            <h3>Speech to Sign</h3>
            <p>Work toward converting spoken communication into visual signing.</p>
            <div class="status">Explore Speech to Sign →</div>
        </a>

        <a href="/sign-recognition" class="card clickable">
            <div class="icon">📷</div>
            <h3>Sign Recognition</h3>
            <p>Explore camera-based AI recognition of signs and their meanings.</p>
            <div class="status">Explore Recognition →</div>
        </a>

        <a href="/dictionary" class="card clickable">
            <div class="icon">📚</div>
            <h3>Sign Learning Hub</h3>
            <p>Build a learning space for Zimbabwean Sign Language vocabulary.</p>
           <div class="status">Open Sign Dictionary →</div>
        </a>

    </div>

</section>

<section class="about" id="about">
    <div class="tag">OUR VISION</div>
    <h2>Technology That Brings People Together</h2>
    <p>
        SignAI Zimbabwe aims to combine artificial intelligence,
        sign language resources and accessible digital experiences
        to support a more inclusive society.
    </p>
</section>

<footer>
    <div class="logo">SignAI <span>Zimbabwe</span></div>
    <p>Building inclusive communication through AI.</p>
    <small>SignAI Zimbabwe | Early Development Prototype</small>
</footer>

</body>
</html>
"""

# =========================================================
# TEXT TO SIGN
# =========================================================

TEXT_TO_SIGN_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Text to Sign | SignAI Zimbabwe</title>
</head>
<body>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    font-family: "Segoe UI", Arial, sans-serif;
    background: #f2f6ff;
    color: #142449;
}
header {
    padding: 22px 7%;
    background: #101e45;
    color: white;
    font-size: 22px;
    font-weight: bold;
}
header span { color: #55a1ff; }
.container {
    max-width: 850px;
    margin: 60px auto;
    padding: 20px;
}
.panel {
    background: white;
    padding: 40px;
    border-radius: 18px;
    box-shadow: 0 15px 45px #14244912;
}
.tag {
    color: #2864e8;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 2px;
}
h1 { font-size: 36px; margin: 15px 0; }
p { color: #64728b; line-height: 1.7; }
textarea {
    width: 100%;
    min-height: 140px;
    padding: 18px;
    border: 1px solid #ccd7e8;
    border-radius: 12px;
    font: 16px "Segoe UI", Arial, sans-serif;
    resize: vertical;
    margin-top: 20px;
}
button {
    margin-top: 20px;
    padding: 15px 25px;
    background: #2864e8;
    color: white;
    border: 0;
    border-radius: 9px;
    font-size: 16px;
    font-weight: bold;
    cursor: pointer;
}
button:hover { background: #1749b7; }
.result {
    margin-top: 25px;
    padding: 20px;
    background: #edf3ff;
    border-radius: 12px;
    line-height: 1.7;
}
.back {
    display: inline-block;
    margin-top: 25px;
    color: #2864e8;
    text-decoration: none;
    font-weight: bold;
}
@media(max-width:600px) {
    .container { margin: 25px auto; }
    .panel { padding: 25px; }
    h1 { font-size: 28px; }
}
</style>

<header>SignAI <span>Zimbabwe</span></header>

<div class="container">
    <div class="panel">
        <div class="tag">SIGN LANGUAGE TECHNOLOGY</div>
        <h1>Text to Sign</h1>

        <p>
            Enter a word, sentence or message to begin the
            text-to-sign workflow. Our translation engine and
            verified sign resources are under development.
        </p>

        <form method="POST">
            <textarea name="phrase"
            placeholder="Type your message here..."
            required>{{ phrase }}</textarea>

            <br>
            <button type="submit">Process My Message</button>
        </form>

        {% if result %}
        <div class="result">
            <strong>SignAI Response</strong>
            <p>{{ result }}</p>
        </div>
        {% endif %}

        <a class="back" href="/">← Back to SignAI Home</a>
    </div>
</div>

</body>
</html>
"""

# =========================================================
# SPEECH TO SIGN PLACEHOLDER
# =========================================================

SPEECH_PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Speech to Sign | SignAI Zimbabwe</title>
<style>
body {
    font-family: Segoe UI, Arial, sans-serif;
    background: #edf3ff;
    color: #142449;
    margin: 0;
}
header {
    background: #101e45;
    color: white;
    padding: 22px 7%;
    font-size: 22px;
    font-weight: bold;
}
span { color: #55a1ff; }
main {
    max-width: 750px;
    margin: 60px auto;
    padding: 35px;
    background: white;
    border-radius: 18px;
}
h1 { font-size: 34px; }
p { line-height: 1.8; color: #64728b; }
.notice {
    padding: 20px;
    background: #edf3ff;
    border-radius: 12px;
    margin-top: 25px;
}
a { color: #2864e8; text-decoration: none; font-weight: bold; }
</style>
</head>
<body>
<header>SignAI <span>Zimbabwe</span></header>
<main>
<h1>Speech to Sign</h1>
<p>
This module is planned to support speech capture, speech-to-text
processing and subsequent sign-language presentation.
</p>
<div class="notice">
<strong>Development stage</strong>
<p>
The speech processing and verified sign translation components
have not yet been connected.
</p>
</div>
<p><a href="/">← Back to SignAI Home</a></p>
</main>
</body>
</html>
"""

# =========================================================
# SIGN RECOGNITION PLACEHOLDER
# =========================================================

RECOGNITION_PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sign Recognition | SignAI Zimbabwe</title>
<style>
body {
    font-family: Segoe UI, Arial, sans-serif;
    background: #edf3ff;
    color: #142449;
    margin: 0;
}
header {
    background: #101e45;
    color: white;
    padding: 22px 7%;
    font-size: 22px;
    font-weight: bold;
}
span { color: #55a1ff; }
main {
    max-width: 750px;
    margin: 60px auto;
    padding: 35px;
    background: white;
    border-radius: 18px;
}
h1 { font-size: 34px; }
p { line-height: 1.8; color: #64728b; }
.notice {
    padding: 20px;
    background: #edf3ff;
    border-radius: 12px;
    margin-top: 25px;
}
a { color: #2864e8; text-decoration: none; font-weight: bold; }
</style>
</head>
<body>
<header>SignAI <span>Zimbabwe</span></header>
<main>
<h1>Sign Recognition</h1>
<p>
This module will explore camera-based recognition of
Zimbabwean Sign Language using computer vision and AI models.
</p>
<div class="notice">
<strong>AI research and development</strong>
<p>
Camera capture, dataset collection and sign recognition
models will be developed and validated in later stages.
</p>
</div>
<p><a href="/">← Back to SignAI Home</a></p>
</main>
</body>
</html>
"""

# =========================================================
# SIGN LEARNING HUB PLACEHOLDER
# =========================================================

LEARNING_PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sign Learning Hub | SignAI Zimbabwe</title>
<style>
body {
    font-family: Segoe UI, Arial, sans-serif;
    background: #edf3ff;
    color: #142449;
    margin: 0;
}
header {
    background: #101e45;
    color: white;
    padding: 22px 7%;
    font-size: 22px;
    font-weight: bold;
}
span { color: #55a1ff; }
main {
    max-width: 750px;
    margin: 60px auto;
    padding: 35px;
    background: white;
    border-radius: 18px;
}
h1 { font-size: 34px; }
p { line-height: 1.8; color: #64728b; }
.notice {
    padding: 20px;
    background: #edf3ff;
    border-radius: 12px;
    margin-top: 25px;
}
a { color: #2864e8; text-decoration: none; font-weight: bold; }
</style>
</head>
<body>
<header>SignAI <span>Zimbabwe</span></header>
<main>
<h1>Sign Learning Hub</h1>
<p>
A planned learning platform for Zimbabwean Sign Language
vocabulary, lessons, visual resources and practice activities.
</p>
<div class="notice">
<strong>Learning resources are being prepared</strong>
<p>
The dictionary and learning activities will be developed
using verified sign language resources and community input.
</p>
</div>
<p><a href="/">← Back to SignAI Home</a></p>
</main>
</body>
</html>
"""

# =========================================================
# APPLICATION ROUTES
# =========================================================
@app.route("/")
def home():
    return render_template_string(PAGE)


@app.route("/health")
def health():
    return {
        "status": "online",
        "project": "SignAI Zimbabwe"
    }


@app.route("/text-to-sign", methods=["GET", "POST"])
def text_to_sign():
    phrase = ""
    result = ""

    if request.method == "POST":
        phrase = request.form.get("phrase", "").strip()

        if phrase:
            result = (
                "Your phrase has been received successfully. "
                "The translation engine and verified Zimbabwean "
                "Sign Language resources are planned for the "
                "next development phase."
            )
        else:
            result = "Please enter a phrase first."

    return render_template_string(
        TEXT_TO_SIGN_PAGE,
        phrase=phrase,
        result=result
    )


@app.route("/speech-to-sign")
def speech_to_sign():
    return render_template_string(SPEECH_PAGE)


@app.route("/sign-recognition")
def sign_recognition():
    return render_template_string(RECOGNITION_PAGE)


@app.route("/learning-hub")
def learning_hub():
    return render_template_string(LEARNING_PAGE)

@app.route("/dictionary")
def dictionary():
    query = request.args.get("q", "").strip().lower()
    all_entries = load_dictionary()

    if query:
        entries = [
            item for item in all_entries
            if query in item["word"].lower()
            or query in item["category"].lower()
            or query in item["description"].lower()
        ]
    else:
        entries = all_entries

    return render_template_string(
        DICTIONARY_PAGE,
        entries=entries,
        query=request.args.get("q", "")
    )



# =========================================================
# START SERVER
# =========================================================
   
LEARNING_DETAIL_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SignAI | Sign Learning</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f1f5ff;
            color: #102044;
            margin: 0;
            padding: 40px;
        }
        .container {
            max-width: 850px;
            margin: auto;
        }
        .card {
            background: white;
            padding: 30px;
            border-radius: 18px;
            margin-top: 25px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.05);
        }
        h1, h2 {
            color: #2864f0;
        }
        .sign-area {
            background: #eaf0ff;
            border: 2px dashed #8ba9ef;
            border-radius: 15px;
            padding: 50px 20px;
            text-align: center;
            margin: 25px 0;
        }
        .status {
            background: #fff5dc;
            color: #8a5a00;
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
        }
        a {
            color: #2864f0;
            font-weight: bold;
            text-decoration: none;
        }
        .btn {
            background: #2864f0;
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            display: inline-block;
            margin-top: 15px;
        }
    </style>
</head>
<body>
    <div class="container">
        <a href="/dictionary">← Back to Sign Dictionary</a>

        <div class="card">
            <h1>{{ item.word }}</h1>
            <p><strong>Category:</strong> {{ item.category }}</p>
            <p><strong>Meaning:</strong> {{ item.description }}</p>

            <div class="sign-area">
    <h2>🎥 Sign Video Demonstration</h2>

    {% set video_name = item.word.lower().replace(" ", "_") %}

    {% if video_name in ["hello", "thank_you", "please", "yes", "no", "help", "water", "food"] %}

        <video width="100%" controls preload="metadata" style="max-width:650px; border-radius:12px;">
            <source src="/static/videos/{{ video_name }}_audio.mp4" type="video/mp4">
            Your browser does not support video playback.
        </video>

        <p>Video demonstration for: <strong>{{ item.word }}</strong></p>
        <p>Verified Zimbabwean Sign Language video resource pending validation.</p>

    {% else %}
        <p>Video demonstration is not yet available for this sign.</p>
    {% endif %}
</div>

            <h2>Learn the Sign</h2>
            <p>Verified handshape and movement instructions will be added
            when an authentic Zimbabwean Sign Language resource is available.</p>

            <h2>Practice</h2>
            <p>Practice guidance and sign recognition activities are planned
            for a future development phase.</p>

            <div class="status">
                {{ item.status }}
            </div>

  {% if learned %}
    <p style="color:green; font-weight:bold;">
        ✓ This sign is marked as learned!
    </p>
{% else %}
    <form method="POST">
        <button class="btn" type="submit">
            Mark as Learned ✓
        </button>
    </form>
{% endif %}

<a class="btn" href="/dictionary">Return to Dictionary</a>
        </div>
    </div>
</body>
</html>
"""
       
@app.route("/learn/<word>", methods=["GET", "POST"])
def learn_sign(word):
    all_entries = load_dictionary()

    item = next(
        (
            entry for entry in all_entries
            if entry["word"].lower() == word.lower()
        ),
        None
    )

    if item is None:
        return "Dictionary entry not found", 404

    # Temporary demo learner until login is implemented
    learner_id = "demo_learner"

    if request.method == "POST":
        mark_as_learned(learner_id, item["word"])

    learned_words = get_learned_words(learner_id)

    return render_template_string(
        LEARNING_DETAIL_PAGE,
        item=item,
        learned=item["word"].upper() in learned_words
    )

	
@app.route("/progress")
def learner_progress():
    learner_id = "demo_learner"

    all_entries = load_dictionary()
    learned_words = get_learned_words(learner_id)

    total_signs = len(all_entries)
    learned_count = len(learned_words)
    achievements = []

    if learned_count >= 1:
        achievements.append({
            "name": "First Steps",
            "icon": "🌱",
            "message": "You have learned your first sign!"
        })

    if learned_count >= 5:
        achievements.append({
            "name": "Sign Explorer",
            "icon": "📚",
            "message": "You have learned 5 or more signs!"
        })

    if learned_count >= 10:
        achievements.append({
            "name": "Sign Champion",
            "icon": "🏆",
            "message": "You have learned 10 or more signs!"
        })

    progress_percent = (
        round((learned_count / total_signs) * 100)
        if total_signs > 0
        else 0
    )

    learned_entries = [
        entry for entry in all_entries
        if entry["word"].upper() in learned_words
    ]

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Learner Progress | SignAI Zimbabwe</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f0f4ff;
                color: #17345c;
                margin: 0;
                padding: 30px;
            }
            .container {
                max-width: 900px;
                margin: auto;
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 4px 15px #00000015;
            }
            h1, h2 {
                color: #2864e8;
            }
            .cards {
                display: flex;
                gap: 20px;
                flex-wrap: wrap;
            }
            .card {
                flex: 1;
                min-width: 180px;
                padding: 20px;
                border-radius: 12px;
                background: #e7efff;
            }
            .number {
                font-size: 32px;
                font-weight: bold;
                color: #2864e8;
            }
            .progress-bar {
                background: #dbe4f5;
                height: 22px;
                border-radius: 20px;
                overflow: hidden;
            }
            .progress-fill {
                background: #22a06b;
                height: 100%;
                width: {{ progress_percent }}%;
            }
            .sign-item {
                padding: 12px;
                margin: 10px 0;
                background: #f4f7ff;
                border-radius: 8px;
            }
            .btn {
                display: inline-block;
                padding: 12px 20px;
                margin-top: 20px;
                background: #2864e8;
                color: white;
                text-decoration: none;
                border-radius: 8px;
		.achievements {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    margin: 25px 0;
}

.achievement-card {
    background: linear-gradient(135deg, #17345c, #2563eb);
    color: white;
    padding: 22px;
    border-radius: 15px;
    width: 220px;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.12);
    text-align: center;
}

.achievement-icon {
    font-size: 40px;
}

.achievement-card h3 {
    margin: 12px 0;
}

.achievement-card p {
    font-size: 14px;
}
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>SignAI Zimbabwe</h1>
            <h2>Learner Progress Dashboard</h2>

            <div class="cards">
                <div class="card">
                    <p>Total Signs</p>
                    <div class="number">{{ total_signs }}</div>
                </div>

                <div class="card">
                    <p>Signs Learned</p>
                    <div class="number">{{ learned_count }}</div>
                </div>

                <div class="card">
                    <p>Progress</p>
                    <div class="number">{{ progress_percent }}%</div>
                </div>
            </div>

            <h2>Your Learning Progress</h2>
            <div class="progress-bar">
                <div class="progress-fill"></div>
            </div>

            <p>{{ learned_count }} out of {{ total_signs }} signs completed.</p>
		<h2>🏆 Your Achievements</h2>

<div class="achievements">
    {% if achievements %}
        {% for achievement in achievements %}
            <div class="achievement-card">
                <span class="achievement-icon">{{ achievement["icon"] }}</span>
                <h3>{{ achievement["name"] }}</h3>
                <p>{{ achievement["message"] }}</p>
            </div>
        {% endfor %}
    {% else %}
        <p>Keep learning! Your first achievement awaits.</p>
    {% endif %}
</div>
            <h2>Learned Signs</h2>

            {% if learned_entries %}
                {% for entry in learned_entries %}
                    <div class="sign-item">
                        <strong>{{ entry["word"] }}</strong>
                        <a href="/learn/{{ entry['word'] }}">Review Sign</a>
                    </div>
                {% endfor %}
            {% else %}
                <p>You have not marked any signs as learned yet.</p>
            {% endif %}

            <a class="btn" href="/dictionary">Explore Sign Dictionary</a>
        </div>
    </body>
    </html>
    """,
    total_signs=total_signs,
    learned_count=learned_count,
    progress_percent=progress_percent,
        learned_entries=learned_entries,
    achievements=achievements
    )

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
