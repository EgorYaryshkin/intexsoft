from contextlib import asynccontextmanager
import json
import os
from typing import List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "db"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "quiz_db"),
        user=os.getenv("POSTGRES_USER", "quiz_user"),
        password=os.getenv("POSTGRES_PASSWORD", "quiz_pass"),
    )


def init_db() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS quizzes (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS questions (
                    id SERIAL PRIMARY KEY,
                    quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
                    text TEXT NOT NULL,
                    options JSONB NOT NULL,
                    correct_option TEXT NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS submissions (
                    id SERIAL PRIMARY KEY,
                    quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL
                )
                """
            )
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Quiz Service API", lifespan=lifespan)


class QuestionCreate(BaseModel):
    text: str
    options: List[str]
    correct_option: str


class QuizCreate(BaseModel):
    title: str
    questions: List[QuestionCreate]


class AnswerItem(BaseModel):
    question_id: int
    selected_option: str


class QuizSubmit(BaseModel):
    answers: List[AnswerItem]


@app.get("/health")
def health():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
    return {"status": "ok"}


@app.post("/quizzes", status_code=201)
def create_quiz(payload: QuizCreate):
    if not payload.questions:
        raise HTTPException(status_code=400, detail="Quiz must contain at least one question")
    for question in payload.questions:
        if question.correct_option not in question.options:
            raise HTTPException(
                status_code=400,
                detail="Correct option must be present in options list",
            )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO quizzes (title) VALUES (%s) RETURNING id",
                (payload.title,),
            )
            quiz_id = cur.fetchone()[0]
            created_questions = []
            for question in payload.questions:
                cur.execute(
                    """
                    INSERT INTO questions (quiz_id, text, options, correct_option)
                    VALUES (%s, %s, %s::jsonb, %s)
                    RETURNING id
                    """,
                    (
                        quiz_id,
                        question.text,
                        json.dumps(question.options),
                        question.correct_option,
                    ),
                )
                question_id = cur.fetchone()[0]
                created_questions.append(
                    {
                        "id": question_id,
                        "text": question.text,
                        "options": question.options,
                    }
                )
        conn.commit()

    return {"id": quiz_id, "title": payload.title, "questions": created_questions}


@app.get("/quizzes/{quiz_id}")
def get_quiz(quiz_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title FROM quizzes WHERE id = %s", (quiz_id,))
            quiz_row = cur.fetchone()
            if quiz_row is None:
                raise HTTPException(status_code=404, detail="Quiz not found")

            cur.execute(
                "SELECT id, text, options FROM questions WHERE quiz_id = %s ORDER BY id",
                (quiz_id,),
            )
            question_rows = cur.fetchall()

    questions = []
    for q_id, q_text, q_options in question_rows:
        parsed_options = json.loads(q_options) if isinstance(q_options, str) else q_options
        questions.append({"id": q_id, "text": q_text, "options": parsed_options})

    return {"id": quiz_row[0], "title": quiz_row[1], "questions": questions}


@app.post("/quizzes/{quiz_id}/submit")
def submit_quiz(quiz_id: int, payload: QuizSubmit):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM quizzes WHERE id = %s", (quiz_id,))
            if cur.fetchone() is None:
                raise HTTPException(status_code=404, detail="Quiz not found")

            cur.execute(
                "SELECT id, correct_option FROM questions WHERE quiz_id = %s",
                (quiz_id,),
            )
            rows = cur.fetchall()
            correct_map = {row[0]: row[1] for row in rows}

            score = 0
            counted_questions = set()
            for answer in payload.answers:
                if (
                    answer.question_id in correct_map
                    and answer.question_id not in counted_questions
                ):
                    counted_questions.add(answer.question_id)
                    if answer.selected_option == correct_map[answer.question_id]:
                        score += 1

            total = len(correct_map)
            cur.execute(
                "INSERT INTO submissions (quiz_id, score, total) VALUES (%s, %s, %s)",
                (quiz_id, score, total),
            )
        conn.commit()

    percentage = round((score / total) * 100, 2) if total > 0 else 0.0
    return {
        "quiz_id": quiz_id,
        "score": score,
        "total": total,
        "percentage": percentage,
    }
