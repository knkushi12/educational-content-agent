import streamlit as st
import os
import json
from google import genai

# Page settings
st.set_page_config(
    page_title="Educational Content Development"
)

st.title("Educational Content Development Agent")

st.write(
    "Generate lesson plans, educational content "
    "and quizzes using AI agents."
)

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    st.error(
        "Gemini API key not found. "
        "Configure GEMINI_API_KEY before using the app."
    )
    st.stop()

client = genai.Client(api_key=api_key)


# Function to communicate with Gemini
def ask_gemini(prompt):

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


# TOOL 1: Generate learning objectives
def objective_generator(topic, grade):

    prompt = f"""
    Create five clear learning objectives for a lesson
    on {topic} for students in {grade}.

    Make the objectives specific and easy to understand.
    Present them as a numbered list.
    """

    return ask_gemini(prompt)


# TOOL 2: Validate quiz questions
def quiz_validator(quiz):

    lines = quiz.split("\n")

    questions = [
        line for line in lines
        if line.strip().startswith(
            ("1.", "2.", "3.", "4.", "5.")
        )
    ]

    if len(questions) >= 5:
        return "Quiz validation passed: At least five numbered questions found."

    return "Quiz validation failed: Please generate at least five numbered questions."


# Agent 1: Curriculum Planning Agent
def curriculum_agent(topic, grade):

    objectives = objective_generator(topic, grade)

    return objectives


# Agent 2: Content Creation Agent
def content_agent(topic, grade, objectives):

    prompt = f"""
    You are an educational content creation agent.

    Create a structured lesson for {grade} students
    about {topic}.

    Use these learning objectives:
    {objectives}

    Include:
    1. Introduction
    2. Explanation of the topic
    3. Important concepts
    4. Examples
    5. Summary

    Keep the language suitable for the specified grade.
    """

    return ask_gemini(prompt)


# Agent 3: Assessment Agent
def assessment_agent(topic, grade, lesson):

    prompt = f"""
    You are an educational assessment agent.

    Create five multiple-choice questions based on
    the following lesson.

    Topic: {topic}
    Grade: {grade}

    Lesson:
    {lesson}

    For each question:
    - Give four options.
    - Identify the correct answer.
    - Give a short explanation.

    Number the questions from 1 to 5.
    """

    return ask_gemini(prompt)


# Main application inputs
st.subheader("Enter Lesson Details")

topic = st.text_input(
    "Enter the topic",
    placeholder="Example: Photosynthesis"
)

grade = st.selectbox(
    "Select student level",
    [
        "Class 8",
        "Class 9",
        "Class 10",
        "Class 11",
        "Class 12"
    ]
)

# Workflow state and logs
if "workflow_logs" not in st.session_state:
    st.session_state.workflow_logs = []

if st.button("Generate Educational Content"):

    if not topic.strip():

        st.warning("Please enter a topic.")

    else:

        st.session_state.workflow_logs = []

        try:

            with st.spinner("Agents are working..."):

                # Step 1
                st.session_state.workflow_logs.append(
                    "Curriculum Planning Agent started."
                )

                objectives = curriculum_agent(
                    topic,
                    grade
                )

                st.session_state.workflow_logs.append(
                    "Learning objectives generated."
                )

                # Step 2
                st.session_state.workflow_logs.append(
                    "Content Creation Agent started."
                )

                lesson = content_agent(
                    topic,
                    grade,
                    objectives
                )

                st.session_state.workflow_logs.append(
                    "Lesson content generated."
                )

                # Step 3
                st.session_state.workflow_logs.append(
                    "Assessment Agent started."
                )

                quiz = assessment_agent(
                    topic,
                    grade,
                    lesson
                )

                st.session_state.workflow_logs.append(
                    "Quiz generated."
                )

                # Step 4: Validate quiz
                validation = quiz_validator(quiz)

                st.session_state.workflow_logs.append(
                    validation
                )

                # Save workflow outputs
                st.session_state.objectives = objectives
                st.session_state.lesson = lesson
                st.session_state.quiz = quiz
                st.session_state.validation = validation

            st.success("Workflow completed!")

        except Exception as error:

            st.session_state.workflow_logs.append(
                "Workflow failed: " + str(error)
            )

            st.error(
                "An error occurred while generating content. "
                "Please try again."
            )


# Display generated content
if "objectives" in st.session_state:

    st.subheader("Learning Objectives")
    st.write(st.session_state.objectives)

    st.subheader("Lesson Content")
    st.write(st.session_state.lesson)

    st.subheader("Quiz")
    st.write(st.session_state.quiz)

    st.subheader("Quiz Validation")
    st.write(st.session_state.validation)

    st.subheader("Workflow Logs")

    for log in st.session_state.workflow_logs:
        st.write("- " + log)

    # Human review before downloading
    st.subheader("Review Generated Content")

    approved = st.checkbox(
        "I have reviewed the generated educational content."
    )

    if approved:

        report = (
            "LEARNING OBJECTIVES\n\n"
            + st.session_state.objectives
            + "\n\nLESSON CONTENT\n\n"
            + st.session_state.lesson
            + "\n\nQUIZ\n\n"
            + st.session_state.quiz
        )

        st.download_button(
            "Download Educational Content",
            report,
            file_name="educational_content.txt"
        )
