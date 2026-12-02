
import random
import os

from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "monster-game-development-key"
)


def new_game():
    session["hp"] = 10
    session["monster_hp"] = 13
    session["turn"] = 0
    session["mons"] = 0
    session["status"] = "playing"
    session["logs"] = [
        "⚔️ モンスターが現れた！",
        "勇者よ、戦闘を開始しよう！"
    ]


def add_log(message):
    logs = session.get("logs", [])
    logs.append(message)
    session["logs"] = logs[-15:]


@app.route("/", methods=["GET", "POST"])
def index():

    if "hp" not in session:
        new_game()

    if request.method == "POST":

        action = request.form.get("action")

        if action == "reset":
            new_game()
            return redirect(url_for("index"))

        if session["status"] != "playing":
            return redirect(url_for("index"))

        hp = session["hp"]
        monster_hp = session["monster_hp"]
        mons = session["mons"]

        # -------------------------
        # プレイヤーの行動
        # -------------------------

        damage = 0

        if action == "physical":

            damage = random.randint(0, 5)

            if damage == 5:
                add_log("💥 会心の一撃！")
                add_log(f"モンスターに{damage}ダメージ！")
            else:
                add_log("⚔️ 物理攻撃！")
                add_log(f"モンスターに{damage}ダメージ！")

        elif action == "magic":

            damage = 3
            add_log("✨ 魔法攻撃！")
            add_log("モンスターに3ダメージ！")

        elif action == "heal":

            cure = random.randint(2, 4)
            old_hp = hp
            hp = min(10, hp + cure)

            add_log("💚 回復の呪文！")

            actual_cure = hp - old_hp

            if hp == 10:
                add_log("HPが全回復した！")
            else:
                add_log(f"HPが{actual_cure}回復した！")

        else:
            add_log("無効な行動です。")
            return redirect(url_for("index"))

        # モンスターHP更新
        monster_hp -= damage

        # -------------------------
        # モンスター撃破判定
        # -------------------------

        if monster_hp <= 0:

            monster_hp = 0
            session["monster_hp"] = monster_hp
            session["hp"] = hp
            session["turn"] += 1
            session["status"] = "win"

            add_log("🎉 モンスターを倒した！")
            add_log(f"{session['turn']}ターンで勝利！")

            return redirect(url_for("index"))

        # -------------------------
        # モンスターの反撃
        # 元のプログラムの行動ロジックを維持
        # -------------------------

        monster_messages = [
            "",
            "モンスターは様子を伺っている。",
            "モンスターは何もしない。",
            ""
        ]

        if mons == 1:

            hp -= 5

            add_log("🔥 モンスターのブレス！")
            add_log("5ダメージ！")

            mons = 3

        else:

            mons = random.randint(0, 2)

            if mons == 0:

                monster_damage = random.randint(0, 4) % 4 + 1

                hp -= monster_damage

                add_log("👹 モンスターの攻撃！")
                add_log(f"{monster_damage}ダメージ！")

            else:
                add_log(monster_messages[mons])

        session["hp"] = hp
        session["monster_hp"] = monster_hp
        session["mons"] = mons
        session["turn"] += 1

        # -------------------------
        # プレイヤー敗北判定
        # -------------------------

        if hp <= 0:

            session["hp"] = 0
            session["status"] = "lose"

            add_log("あなたの負け……")
            add_log("GAME OVER")

        else:

            add_log(f"あなたの残りHP：{hp}")

        return redirect(url_for("index"))

    return render_template(
        "index.html",
        hp=session["hp"],
        monster_hp=session["monster_hp"],
        turn=session["turn"],
        status=session["status"],
        logs=list(reversed(session["logs"]))
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7860)
