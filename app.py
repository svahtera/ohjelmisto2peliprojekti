from flask import Flask, request

app = Flask(__name__)

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.get("/peli.html")
def game_page():
    return app.send_static_file("peli.html")

@app.get("/leaderboard.html")
def leaderboard_page():
    return app.send_static_file("leaderboard.html")

if __name__ == '__main__':
    app.run(use_reloader=True, host='127.0.0.1', port=3000)