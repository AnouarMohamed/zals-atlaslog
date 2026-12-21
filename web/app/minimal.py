from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return "AtlasLog - GRP04 - service web\n"
