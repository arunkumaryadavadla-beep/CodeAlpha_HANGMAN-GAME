
from flask import Flask, render_template, session, request, redirect, url_for
import random

app = Flask(__name__)
app.secret_key = "hangman_game_secret_key"

WORDS = [
    "DEMON",
    "DEVIL",
    "CURSE",
    "GHOST",
    "NIGHT"
]

MAX_WRONG_GUESSES = 5
MAX_STONES = 5


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/start")
def start_game():
    word = random.choice(WORDS)

    session["word"] = word
    session["guessed_letters"] = []
    session["wrong_guesses"] = 0
    session["stones"] = 0
    session["game_status"] = "playing"
    session["last_guess_result"] = None

    return redirect(url_for("game"))


@app.route("/game", methods=["GET", "POST"])
def game():

    if "word" not in session:
        return redirect(url_for("home"))

    if request.method == "POST":

        letter = request.form.get("letter", "").upper().strip()
        session["last_guess_result"] = None

        if (
            len(letter) == 1
            and letter.isalpha()
            and session["game_status"] == "playing"
            and letter not in session["guessed_letters"]
        ):

            session["guessed_letters"].append(letter)

            if letter in session["word"]:
                session["last_guess_result"] = "correct"
                session["stones"] = min(
                    MAX_STONES,
                    session["stones"] + 1
                )

            else:
                session["last_guess_result"] = "wrong"
                session["wrong_guesses"] += 1

            word = session["word"]
            guessed = session["guessed_letters"]

            if all(char in guessed for char in word):
                session["game_status"] = "won"

            elif session["wrong_guesses"] >= MAX_WRONG_GUESSES:
                session["game_status"] = "lost"

            session.modified = True

    word = session["word"]
    guessed = session["guessed_letters"]

    display_word = " ".join(
        letter if letter in guessed else "_"
        for letter in word
    )

    return render_template(
        "game.html",
        display_word=display_word,
        guessed_letters=guessed,
        wrong_guesses=session["wrong_guesses"],
        remaining=MAX_WRONG_GUESSES - session["wrong_guesses"],
        stones=session["stones"],
        game_status=session["game_status"],
        secret_word=word,
        last_guess_result=session.get("last_guess_result")
    )


@app.route("/restart")
def restart():
    session.clear()
    return redirect(url_for("start_game"))


if __name__ == "__main__":
    app.run(debug=True)
