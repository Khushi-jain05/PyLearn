"""Clicks every button/control in the app and checks nothing breaks.

Run:  python -m dev.test_app_buttons
(The AI chat is tested with a fake AI reply, so no API key is used.)
"""
import os
from streamlit.testing.v1 import AppTest

from agent import llm
from agent.samples import PROBLEMS
from agent.interpreter import run_program

BY_ID_TEST = {p['id']: p for p in PROBLEMS}

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def text_of(at):
    return (" ".join(m.value for m in at.markdown) + " " + " ".join(c.value for c in at.caption)
            + " " + " ".join(h.proto.body for h in at.get("html")))


def fresh():
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not at.exception, at.exception
    return at


def btn(at, label_start):
    return next(b for b in at.button if b.label.startswith(label_start))


# ---------- without an AI key (even if secrets.toml has one)
real_get_key = llm.get_api_key
llm.get_api_key = lambda *args: None
at = fresh()
check("page loads, brand is PyLearn", "PyLearn" in text_of(at))

pages = {"Misconceptions": "22 misconceptions this tutor", "How it works": "How the tutor decides",
         "Practice": "Check answer"}
for i, (page, marker) in enumerate([("Misconceptions", None), ("How it works", None), ("Practice", None)]):
    idx = ["Practice", "Misconceptions", "How it works"].index(page)
    at.button(key=f"nav_{idx}").click().run()
    shown = pages[page] in text_of(at) or any(pages[page] in b.label for b in at.button)
    check(f"nav: {page} page opens", not at.exception and shown)
at.button(key="nav_1").click().run()
check("misconceptions page lists all 22", text_of(at).count("·") >= 22)
at.button(key="nav_0").click().run()

for level in ["Easy", "Medium", "Hard", "All levels"]:
    at.selectbox(key="level").set_value(level).run()
    check(f"level filter: {level}", not at.exception)

ok = True
for p in PROBLEMS:
    at.pills(key="problem_pills").set_value(p["id"]).run()
    ok = ok and not at.exception and p["title"] in text_of(at)
check(f"every problem pill opens its problem ({len(PROBLEMS)})", ok)

at.pills(key="problem_pills").set_value("p4").run()
check("teach button disabled before any answer", btn(at, "📘").disabled)

at.text_area(key="pred_p4").set_value("4").run()
btn(at, "▶ Check").click().run()
check("Check answer: diagnoses '+= always adds 1'", "+= always adds 1" in text_of(at))
check("Result tab shows the prediction", "YOU SAID" in text_of(at))
check("Real output tab unlocked (shows 14)", "REAL OUTPUT" in text_of(at) and "14" in text_of(at))
check("How it decided tab shows matches", "matches" in text_of(at))

btn(at, "✨ Get AI hint").click().run()
check("Get AI hint adds another reply", text_of(at).count("Likely misunderstanding") >= 2)

btn(at, "📘").click().run()
t = text_of(at)
check("Teach me: built-in lesson + step-by-step dry run", "Lesson" in t and "Turn 1" in t)
check("no-key note shown instead of chat box", "Add a Groq API key" in t)

btn(at, "↺ Reset").click().run()
check("Reset clears the chat", "Make a prediction" in text_of(at))
check("Reset clears the prediction box", at.text_area(key="pred_p4").value == "")

at.pills(key="problem_pills").set_value("custom").run()
at.text_area(key="custom_code").set_value("for i in range(5):\n    if i == 3:\n        break\n    print(i)").run()
at.text_area(key="pred_custom").set_value("0\n1\n2\n4").run()
btn(at, "▶ Check").click().run()
check("Your own code: diagnosis works", "break treated like continue" in text_of(at))

at.text_area(key="pred_custom").set_value("0 1 2").run()
btn(at, "▶ Check").click().run()
check("correct answer is recognised", "Correct" in text_of(at))

at.text_area(key="custom_code").set_value("import os").run()
btn(at, "▶ Check").click().run()
check("unsupported code handled politely", not at.exception and "can't check" in text_of(at).lower().replace("&#x27;", "'"))

check("teacher view present", any("Teacher view" in e.label for e in at.expander))

# ---------- with an AI key (fake reply, no network)
llm.get_api_key = lambda *args: "test-key"
calls = []


def fake_ask(api_key, facts, history, model=None, timeout=30):
    calls.append((facts, list(history)))
    return "**Fake tutor reply** about your loop.", None


llm.ask_tutor = fake_ask
at = fresh()
at.pills(key="problem_pills").set_value("p4").run()
at.text_area(key="pred_p4").set_value("4").run()
btn(at, "▶ Check").click().run()
btn(at, "📘").click().run()
check("Teach me with AI key: AI lesson shown", "Fake tutor reply" in text_of(at))
check("AI got verified facts (real output 14)", calls and "Real output:\n```\n14" in calls[-1][0])

at.text_input(key="chat_box").set_value("why 14?")
next(b for b in at.button if b.label == "➤").click().run()
check("chat box sends a message and gets a reply",
      len(calls) == 2 and calls[-1][1][-1]["content"] == "why 14?"
      and text_of(at).count("Fake tutor reply") == 2)

# Correct answer on a set problem: celebration + Next question moves on.
at = fresh()
at.pills(key="problem_pills").set_value("p1").run()
real = run_program(BY_ID_TEST["p1"]["code"])[0]
at.text_area(key="pred_p1").set_value(real).run()
btn(at, "▶ Check").click().run()
check("correct answer shows a Next question button",
      any(b.label == "Next question →" for b in at.button))
check("correct answer fires the confetti", "pylearn-confetti" in str(at))
next_button = [b for b in at.button if b.label == "Next question →"][0]
next_button.click().run()
check("Next question moves to the next problem", at.session_state["problem"] == "p2")

failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
