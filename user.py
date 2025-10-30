import streamlit as st
import json
import os
import random
import urllib.parse

st.set_page_config(page_title="Quiz App - Student", page_icon="🎯")
st.title("🎯 Take the Quiz")

QUESTIONS_FILE = "questions.json"
RESULTS_FILE = "results.json"

# === FORCE RELOAD QUESTIONS EACH TIME ===
def load_questions():
    if not os.path.exists(QUESTIONS_FILE):
        st.error("❌ No quiz data found! Please contact the admin.")
        st.stop()
    try:
        with open(QUESTIONS_FILE, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            else:
                st.error("⚠️ Invalid question format.")
                st.stop()
    except json.JSONDecodeError:
        st.error("⚠️ Quiz data corrupted. Please contact the admin.")
        st.stop()

# === REFRESH BUTTON ===
if st.button("🔄 Refresh Quiz Data"):
    if "user_answers" in st.session_state:
        del st.session_state["user_answers"]
    if "question_order" in st.session_state:
        del st.session_state["question_order"]
    if "last_topic" in st.session_state:
        del st.session_state["last_topic"]
    st.cache_data.clear()
    st.rerun()

# === LOAD QUESTIONS ===
questions = load_questions()

if not questions:
    st.warning("No questions available yet.")
    st.stop()

# === SELECT TOPIC ===
topics = sorted(set(q["topic"] for q in questions))

query_params = st.query_params
preselected_topic = query_params.get("topic", [None])[0] if query_params else None
selected_topic = st.selectbox(
    "📚 Choose a Topic",
    topics,
    index=(topics.index(preselected_topic) if preselected_topic in topics else 0)
)

# === STUDENT INFO ===
name = st.text_input("👤 Enter your name:")

# === RESET WHEN TOPIC CHANGES OR QUESTION COUNT CHANGES ===
topic_questions = [q for q in questions if q["topic"] == selected_topic]
current_count = len(topic_questions)

if "last_topic" not in st.session_state or "last_count" not in st.session_state or \
   st.session_state.last_topic != selected_topic or st.session_state.last_count != current_count:
    st.session_state.last_topic = selected_topic
    st.session_state.last_count = current_count
    st.session_state.user_answers = {}
    st.session_state.question_order = random.sample(topic_questions, len(topic_questions))

topic_questions = st.session_state.question_order

st.write(f"🧩 Total Questions: {len(topic_questions)}")
st.divider()
st.subheader(f"🧠 Quiz on {selected_topic}")

# === SHOW QUESTIONS ===
for i, q in enumerate(topic_questions):
    st.markdown(f"**Q{i+1}: {q['question']}**")
    key = f"{selected_topic}_{i}"
    answer = st.radio(
        "Select your answer:",
        list(q["options"].keys()),
        format_func=lambda x: f"{x}) {q['options'][x]}",
        key=key
    )
    st.session_state.user_answers[q["question"]] = answer
    st.write("---")

# === SUBMIT QUIZ ===
if st.button("✅ Submit Quiz"):
    if not name.strip():
        st.warning("⚠️ Please enter your name before submitting.")
        st.stop()

    unanswered = [q for q in topic_questions if q["question"] not in st.session_state.user_answers]
    if unanswered:
        st.warning("⚠️ Please answer all questions before submitting.")
        st.stop()

    correct_count = sum(
        1 for q in topic_questions if st.session_state.user_answers[q["question"]] == q["answer"]
    )
    total = len(topic_questions)
    st.success(f"🎉 {name}, you scored {correct_count}/{total}!")
    st.balloons()

    # === SAVE RESULT ===
    result_entry = {"name": name, "topic": selected_topic, "score": correct_count, "total": total}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r") as f:
                results = json.load(f)
        except json.JSONDecodeError:
            results = []
    else:
        results = []
    results.append(result_entry)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=4)