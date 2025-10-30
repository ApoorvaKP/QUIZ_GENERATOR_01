import streamlit as st
import json
import os
import urllib.parse

st.set_page_config(page_title="Admin - Quiz Creator", page_icon="🧑‍💼")
st.title("🧑‍💼 Quiz Creator - Admin Panel")

QUESTIONS_FILE = "questions.json"
RESULTS_FILE = "results.json"

# === LOAD EXISTING QUESTIONS ===
def load_questions():
    if os.path.exists(QUESTIONS_FILE):
        try:
            with open(QUESTIONS_FILE, "r") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, ValueError):
            return []
    return []

questions = load_questions()

# === Initialize session state ===
for key, default in {
    "topic": "",
    "question": "",
    "A": "",
    "B": "",
    "C": "",
    "D": "",
    "answer": "A",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# === Reset form after submission ===
if st.session_state.get("reset_form"):
    for key in ["topic", "question", "A", "B", "C", "D"]:
        st.session_state[key] = ""
    st.session_state.answer = "A"
    st.session_state["reset_form"] = False

# === ADD NEW QUESTION ===
st.subheader("➕ Add New Question")

with st.form("add_question_form", clear_on_submit=False):
    topic = st.text_input("Topic:", value=st.session_state.topic, key="topic")
    question = st.text_area("Question:", value=st.session_state.question, key="question")
    options = {
        "A": st.text_input("Option A:", value=st.session_state.A, key="A"),
        "B": st.text_input("Option B:", value=st.session_state.B, key="B"),
        "C": st.text_input("Option C:", value=st.session_state.C, key="C"),
        "D": st.text_input("Option D:", value=st.session_state.D, key="D"),
    }
    answer = st.selectbox("Correct Answer:", ["A", "B", "C", "D"], index=["A", "B", "C", "D"].index(st.session_state.answer), key="answer")
    submitted = st.form_submit_button("Add Question ✅")

if submitted:
    if topic and question and all(options.values()):
        new_q = {
            "topic": topic.strip(),
            "question": question.strip(),
            "options": options,
            "answer": answer,
        }
        questions.append(new_q)
        with open(QUESTIONS_FILE, "w") as f:
            json.dump(questions, f, indent=4)
        st.success("✅ Question added successfully!")
        st.session_state["reset_form"] = True
        st.rerun()
    else:
        st.warning("⚠️ Please fill in all fields.")

# === VIEW / EDIT / DELETE QUESTIONS ===
if questions:
    st.divider()
    st.subheader("📚 Existing Questions")

    for i, q in enumerate(questions):
        with st.expander(f"Q{i+1}: {q['question']} ({q['topic']})"):
            st.write(f"**A:** {q['options']['A']}")
            st.write(f"**B:** {q['options']['B']}")
            st.write(f"**C:** {q['options']['C']}")
            st.write(f"**D:** {q['options']['D']}")
            st.write(f"✅ **Correct Answer:** {q['answer']}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button(f"📝 Edit {i+1}", key=f"edit_{i}"):
                    st.session_state["edit_index"] = i
                    st.rerun()
            with col2:
                if st.button(f"🗑 Delete {i+1}", key=f"del_{i}"):
                    del questions[i]
                    with open(QUESTIONS_FILE, "w") as f:
                        json.dump(questions, f, indent=4)
                    st.success(f"❌ Deleted Question {i+1}")
                    st.rerun()
else:
    st.info("No questions available yet. Add some!")

# === EDIT MODE ===
if "edit_index" in st.session_state:
    idx = st.session_state["edit_index"]
    q = questions[idx]
    st.divider()
    st.subheader(f"✏️ Edit Question {idx + 1}")

    new_topic = st.text_input("Edit Topic:", value=q["topic"])
    new_question = st.text_area("Edit Question:", value=q["question"])
    new_options = {
        "A": st.text_input("Edit Option A:", value=q["options"]["A"]),
        "B": st.text_input("Edit Option B:", value=q["options"]["B"]),
        "C": st.text_input("Edit Option C:", value=q["options"]["C"]),
        "D": st.text_input("Edit Option D:", value=q["options"]["D"]),
    }
    new_answer = st.selectbox("Edit Correct Answer:", ["A", "B", "C", "D"], index=["A", "B", "C", "D"].index(q["answer"]))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save Changes"):
            questions[idx] = {"topic": new_topic.strip(), "question": new_question.strip(), "options": new_options, "answer": new_answer}
            with open(QUESTIONS_FILE, "w") as f:
                json.dump(questions, f, indent=4)
            st.success("✅ Question updated successfully!")
            del st.session_state["edit_index"]
            st.rerun()
    with col2:
        if st.button("❌ Cancel Edit"):
            del st.session_state["edit_index"]
            st.rerun()

# === SHARE LINK ===
st.divider()
st.subheader("🔗 Share Quiz Link")

if questions:
    base_url = st.text_input("Enter your Streamlit App URL (e.g. https://yourname-quiz.streamlit.app):")
    if base_url and topic:
        encoded_topic = urllib.parse.quote(topic.strip())
        quiz_link = f"{base_url}/?topic={encoded_topic}"
        st.markdown(f"📤 **Share this link with students:**\n[{quiz_link}]({quiz_link})")
        st.info("Students can open this link to take the quiz on that topic.")

# === VIEW RESULTS ===
st.divider()
st.subheader("📊 Student Results")

if os.path.exists(RESULTS_FILE):
    with open(RESULTS_FILE, "r") as f:
        try:
            results = json.load(f)
        except json.JSONDecodeError:
            results = []
else:
    results = []

if results:
    for i, res in enumerate(results):
        col1, col2 = st.columns([4, 1])
        with col1:
            st.write(f"👤 **{res['name']}** | Topic: {res['topic']} | Score: {res['score']}/{res['total']}")
        with col2:
            if st.button("🗑 Delete", key=f"del_result_{i}"):
                del results[i]
                with open(RESULTS_FILE, "w") as f:
                    json.dump(results, f, indent=4)
                st.success(f"✅ Removed result of {res['name']}")
                st.rerun()

    st.divider()
    if st.button("🔥 Clear All Results"):
        results.clear()
        with open(RESULTS_FILE, "w") as f:
            json.dump(results, f, indent=4)
        st.success("✅ All results cleared!")
        st.rerun()
else:
    st.info("No results available yet.")