from flask import Flask, render_template, request, session, redirect, url_for
import random
import time

app = Flask(__name__)
app.secret_key = "quizmaster_secret_2024"

QUESTIONS = [
    {
        "id": 1,
        "question": "What does HTML stand for?",
        "options": [
            "Hyper Text Markup Language",
            "High Tech Modern Language",
            "Hyper Transfer Markup Logic",
            "Home Tool Markup Language"
        ],
        "answer": "Hyper Text Markup Language",
        "category": "HTML"
    },
    {
        "id": 2,
        "question": "Which CSS property is used to change the text color of an element?",
        "options": ["font-color", "text-color", "color", "foreground-color"],
        "answer": "color",
        "category": "CSS"
    },
    {
        "id": 3,
        "question": "Which Python framework is used to build web applications?",
        "options": ["Django only", "Flask only", "Both Django and Flask", "Neither"],
        "answer": "Both Django and Flask",
        "category": "Python"
    },
    {
        "id": 4,
        "question": "What HTTP method is typically used to submit form data to a server?",
        "options": ["GET", "POST", "PUT", "DELETE"],
        "answer": "POST",
        "category": "HTTP"
    },
    {
        "id": 5,
        "question": "In Flask, which decorator is used to define a route?",
        "options": ["@app.url()", "@app.route()", "@flask.path()", "@route.define()"],
        "answer": "@app.route()",
        "category": "Flask"
    },
    {
        "id": 6,
        "question": "What does CSS stand for?",
        "options": [
            "Cascading Style Sheets",
            "Creative Style System",
            "Computer Style Syntax",
            "Colorful Style Sheets"
        ],
        "answer": "Cascading Style Sheets",
        "category": "CSS"
    },
    {
        "id": 7,
        "question": "Which HTML tag is used to link an external CSS file?",
        "options": ["<style>", "<css>", "<link>", "<script>"],
        "answer": "<link>",
        "category": "HTML"
    },
    {
        "id": 8,
        "question": "What is the correct way to start a Flask application in Python?",
        "options": [
            "app.start()",
            "app.run()",
            "flask.begin()",
            "app.launch()"
        ],
        "answer": "app.run()",
        "category": "Flask"
    },
    {
        "id": 9,
        "question": "Which of the following is a valid Python data type?",
        "options": ["integer", "float", "string", "All of the above"],
        "answer": "All of the above",
        "category": "Python"
    },
    {
        "id": 10,
        "question": "In HTML, which tag is used to create a hyperlink?",
        "options": ["<link>", "<href>", "<a>", "<url>"],
        "answer": "<a>",
        "category": "HTML"
    }
]

NEGATIVE_MARKING = -0.25

# Custom Jinja2 filter
def option_letter(index):
    return chr(65 + index)  # 0→A, 1→B, ...

app.jinja_env.filters['option_letter'] = option_letter  # marks deducted per wrong answer

def get_feedback(score, total):
    percentage = (score / total) * 100
    if percentage >= 90:
        return ("🏆 Outstanding!", "You're a Web Dev genius!", "outstanding")
    elif percentage >= 70:
        return ("🌟 Excellent Work!", "You have a strong grasp of the concepts.", "excellent")
    elif percentage >= 50:
        return ("👍 Good Job!", "A solid performance — keep practicing!", "good")
    elif percentage >= 30:
        return ("📚 Keep Learning!", "Review the topics and try again.", "average")
    else:
        return ("💡 Don't Give Up!", "Study the fundamentals and come back stronger.", "poor")


@app.route("/")
def index():
    session.clear()
    return render_template("index.html")


@app.route("/start")
def start():
    questions = QUESTIONS.copy()
    random.shuffle(questions)
    session["questions"] = questions
    session["current"] = 0
    session["score"] = 0
    session["answers"] = {}
    session["start_time"] = time.time()
    session["negative"] = True
    return redirect(url_for("quiz"))


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if "questions" not in session:
        return redirect(url_for("index"))

    questions = session["questions"]
    current = session["current"]

    if request.method == "POST":
        selected = request.form.get("answer")
        qid = str(questions[current]["id"])
        correct_answer = questions[current]["answer"]

        session["answers"][qid] = selected

        if selected == correct_answer:
            session["score"] = session.get("score", 0) + 1
        elif selected and session.get("negative"):
            session["score"] = session.get("score", 0) + NEGATIVE_MARKING

        session["current"] = current + 1
        current = session["current"]

        if current >= len(questions):
            return redirect(url_for("result"))

        return redirect(url_for("quiz"))

    if current >= len(questions):
        return redirect(url_for("result"))

    question = questions[current]
    options = question["options"].copy()
    random.shuffle(options)

    elapsed = int(time.time() - session.get("start_time", time.time()))

    return render_template(
        "quiz.html",
        question=question,
        options=options,
        current=current + 1,
        total=len(questions),
        elapsed=elapsed,
        negative=session.get("negative", True)
    )


@app.route("/result")
def result():
    if "questions" not in session:
        return redirect(url_for("index"))

    questions = session["questions"]
    raw_score = session.get("score", 0)
    score = max(0, raw_score)  # floor at 0 for display
    total = len(questions)
    answers = session.get("answers", {})
    elapsed = int(time.time() - session.get("start_time", time.time()))

    minutes = elapsed // 60
    seconds = elapsed % 60

    title, message, level = get_feedback(score, total)

    # Build review data
    review = []
    for q in questions:
        qid = str(q["id"])
        user_ans = answers.get(qid, "Not answered")
        review.append({
            "question": q["question"],
            "user_answer": user_ans,
            "correct_answer": q["answer"],
            "is_correct": user_ans == q["answer"],
            "category": q["category"]
        })

    return render_template(
        "result.html",
        score=score,
        raw_score=raw_score,
        total=total,
        title=title,
        message=message,
        level=level,
        review=review,
        minutes=minutes,
        seconds=seconds,
        negative=session.get("negative", True)
    )


if __name__ == "__main__":
    app.run(debug=True)
