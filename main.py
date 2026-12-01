from datetime import date
from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"

    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    losing_hands = {"rock": "scissor", "scissor": "paper", "paper": "rock"}
    is_settai = bool(request.form.get("is_settai"))
    if is_settai and hand is None:
        hand = "rock"

    if is_settai and hand in losing_hands:
        cpu = losing_hands[hand]
    else:
        cpu = random.choice(list(losing_hands))

    is_win = hand in losing_hands and losing_hands[hand] == cpu
    if hand not in losing_hands:
        result_message = "後出しはダメです。"
    elif hand == cpu:
        result_message = "あいこ"
    elif is_win:
        result_message = f"{name}の勝ち"
    else:
        result_message = f"{name}の負け"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           is_win=is_win,
                           name=name,
                           hand=hand,
                           cpu=cpu)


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
