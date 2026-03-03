from flask import Flask, request, render_template, session, redirect
from datetime import datetime

app = Flask(__name__)
app.secret_key = "mini-sns-secret"


# ===== ↓ ここにトップページを追加してください ↓ =====
@app.route("/")
def tophtml():
    return render_template ("top.html")

# ===== タイムライン =====
@app.route("/timeline")
def timeline():
    posts = []
    try:
        with open("posts.txt", "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) == 3:
                    posts.append({
                        "name": parts[0],
                        "message": parts[1],
                        "time": parts[2]
                    })
    except FileNotFoundError:
        pass
    posts.reverse()
    return render_template("timeline.html", posts=posts)


# ===== 会員登録 =====
@app.route("/register", methods=["GET", "POST"])
def register():
    error = ""
    if request.method == "POST":
        name = request.form.get("name", "")
        password = request.form.get("password", "")
        if name == "" or password == "":
            error = "すべて入力してください"
        else:
            # 同じ名前がないかチェック
            try:
                with open("users.txt", "r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.strip().split("\t")
                        if len(parts) == 2 and parts[0] == name:
                            error = "そのニックネームは使われています"
                            return render_template("register.html", error=error)
            except FileNotFoundError:
                pass
            # ユーザーを保存
            with open("users.txt", "a", encoding="utf-8") as f:
                f.write(name + "\t" + password + "\n")
            return render_template("register_done.html", name=name)
    return render_template("register.html", error=error)


# ===== ログイン =====
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        name = request.form.get("name", "")
        password = request.form.get("password", "")
        if name == "" or password == "":
            error = "すべて入力してください"
        else:
            # users.txt と照合
            found = False
            try:
                with open("users.txt", "r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.strip().split("\t")
                        if len(parts) == 2 and parts[0] == name and parts[1] == password:
                            found = True
                            break
            except FileNotFoundError:
                pass
            if found:
                session["user"] = name
                return redirect("/timeline")
            else:
                error = "ニックネームかパスワードが違います"
    return render_template("login.html", error=error)


# ===== ログアウト =====
@app.route("/logout")
def logout():
    session.clear()
    return render_template("logout.html")


# ===== 新規投稿 =====
@app.route("/post", methods=["GET", "POST"])
def post():
    if "user" not in session:
        return redirect("/login")
    error = ""
    if request.method == "POST":
        name = session["user"]
        message = request.form.get("message", "")
        if message == "":
            error = "メッセージを入力してください"
        else:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            with open("posts.txt", "a", encoding="utf-8") as f:
                f.write(name + "\t" + message + "\t" + now + "\n")
            return render_template("thanks.html", name=name)
    return render_template("post.html", error=error)


# ===== プロフィール =====
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/login")
    name = session["user"]
    # 投稿数をカウント
    post_count = 0
    try:
        with open("posts.txt", "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) == 3 and parts[0] == name:
                    post_count += 1
    except FileNotFoundError:
        pass
    return render_template("profile.html", name=name, post_count=post_count)


# ===== ↓ ここに新しいページを追加してください ↓ =====


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)