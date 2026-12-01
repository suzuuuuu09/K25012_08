import random
from datetime import date
from secrets import token_urlsafe

from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
# shortcut: 対戦は再起動で終了する。複数プロセスで動かす場合は署名鍵を共有する。
app.secret_key = token_urlsafe(32)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    match = session.get("janken_endless") if request.args.get("endless") == "1" else None
    return render_template('janken_form.html', match=match)


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():
    match = None
    round_token = request.form.get("round_token")
    if round_token is not None:
        match = session.get("janken_endless")
        if match is None:
            return redirect(url_for("janken"), code=303)
        if match["finished"] or round_token != match["round_token"]:
            return redirect(url_for("janken_endless"), code=303)

        name = match["name"]
        is_settai = match["is_settai"]
    else:
        name = request.form.get("name") or "名無しさん"
        is_settai = bool(request.form.get("is_settai"))
        if request.form.get("is_endless"):
            if len(name) > 100:
                return render_template(
                    'janken_form.html', name=name, is_settai=is_settai, is_endless=True,
                    error="エンドレスモードでは名前を100文字以内にしてください。",
                ), 400
            match = {
                "name": name,
                "is_settai": is_settai,
                "wins": 0,
                "losses": 0,
                "ties": 0,
                "finished": False,
            }

    hand = request.form.get("hand")
    losing_hands = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
    if is_settai and hand is None:
        hand = "rock"

    if is_settai and hand in losing_hands:
        cpu = losing_hands[hand]
    else:
        cpu = random.choice(list(losing_hands))

    if hand not in losing_hands:
        outcome = None
        result_message = "後出しはダメです。"
    elif hand == cpu:
        outcome = "ties"
        result_message = "あいこ"
    elif losing_hands[hand] == cpu:
        outcome = "wins"
        result_message = f"{name}の勝ち"
    else:
        outcome = "losses"
        result_message = f"{name}の負け"

    result = {
        "result_message": result_message,
        "is_win": outcome == "wins",
        "name": name,
        "hand": hand,
        "cpu": cpu,
    }
    if match is None:
        return render_template('janken_play.html', **result)

    if outcome is not None:
        match[outcome] += 1
    match["result"] = result
    match["round_token"] = token_urlsafe(16)
    session["janken_endless"] = match
    return redirect(url_for("janken_endless"), code=303)


@app.route('/janken/endless', methods=["GET", "POST"])
def janken_endless():
    match = session.get("janken_endless")
    if match is None:
        return redirect(url_for("janken"))

    if request.method == "POST":
        if request.form.get("round_token") == match["round_token"]:
            match["finished"] = True
            session["janken_endless"] = match
        return redirect(url_for("janken_endless"), code=303)

    return render_template('janken_play.html', match=match, **match["result"])


@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    name = request.form.get("name", "")
    try:
        birthday = date.fromisoformat(request.form.get("birthday", ""))
    except ValueError:
        birthday = None

    if birthday is None or not name.strip():
        return render_template('uranai_play.html', score=1, message="入力不備で占えませんでした")

    today_number = int(date.today().strftime("%Y%m%d"))
    birthday_number = int(birthday.strftime("%Y%m%d"))
    index = abs(today_number - birthday_number) * len(name) % 5
    score = [5, 1, 3, 2, 4][index]

    messages = {
        5: "いつもより良いことが起きます。良かったですね。",
        4: "少し良いことが起きます。でもあまり調子に乗らないように。",
        3: "可もなく不可もなく。刺激が無くて退屈な一日になりそうです。",
        2: "あまり良くないです。こんな占いをしてるから当然の結果です。",
        1: "今日は良くないことが起きます。周りの人を巻き込まないように家から出ないようにしましょう。",
    }
    return render_template('uranai_play.html', score=score, message=messages[score])


if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(port=8888)
