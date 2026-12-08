import os
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DEFAULT_PASSING_PERCENT = float(os.getenv("DEFAULT_PASSING_PERCENT", "60.0"))

app = FastAPI(title="Quiz Testing System API", version="1.0.0")

QUIZZES = {
    1: {
        "id": 1,
        "title": "Основы Python и ООП",
        "duration_minutes": 15,
        "questions": [
            {
                "id": 101,
                "text": "Какой метод инициализирует атрибуты нового объекта в Python?",
                "options": ["__init__", "__start__", "__create__", "__main__"],
            },
            {
                "id": 102,
                "text": "Какая структура данных хранит только уникальные элементы?",
                "options": ["list", "tuple", "set", "dict"],
            },
        ],
    }
}

ANSWER_KEYS: Dict[int, Dict[int, str]] = {
    1: {
        101: "__init__",
        102: "set",
    }
}

ATTEMPTS: Dict[int, dict] = {}


class StartAttemptRequest(BaseModel):
    student_id: str


class AnswerInput(BaseModel):
    question_id: int
    selected_option: str


class SubmitAttemptRequest(BaseModel):
    answers: List[AnswerInput]


@app.get("/api/v1/quizzes")
def list_quizzes():
    return [
        {
            "id": q["id"],
            "title": q["title"],
            "questions_count": len(q["questions"]),
            "duration_minutes": q["duration_minutes"],
        }
        for q in QUIZZES.values()
    ]


@app.get("/api/v1/quizzes/{quiz_id}")
def get_quiz_by_id(quiz_id: int):
    quiz = QUIZZES.get(quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


@app.post("/api/v1/quizzes/{quiz_id}/attempts", status_code=201)
def start_attempt(quiz_id: int, payload: StartAttemptRequest):
    quiz = QUIZZES.get(quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    attempt_id = len(ATTEMPTS) + 1
    attempt = {
        "attempt_id": attempt_id,
        "quiz_id": quiz_id,
        "student_id": payload.student_id,
        "status": "in_progress",
        "score": 0,
        "max_score": len(quiz["questions"]),
        "percentage": 0.0,
        "passed": False,
    }
    ATTEMPTS[attempt_id] = attempt
    return {
        "attempt_id": attempt_id,
        "quiz_id": quiz_id,
        "student_id": payload.student_id,
        "status": "in_progress",
        "questions": quiz["questions"],
    }


@app.post("/api/v1/attempts/{attempt_id}/submit")
def submit_attempt(attempt_id: int, payload: SubmitAttemptRequest):
    attempt = ATTEMPTS.get(attempt_id)
    if attempt is None:
        raise HTTPException(status_code=404, detail="Attempt not found")
    if attempt["status"] == "completed":
        raise HTTPException(status_code=409, detail="Attempt already completed")

    quiz_id = attempt["quiz_id"]
    keys = ANSWER_KEYS[quiz_id]
    valid_questions = {q["id"]: set(q["options"]) for q in QUIZZES[quiz_id]["questions"]}

    score = 0
    seen_questions = set()
    for ans in payload.answers:
        if ans.question_id not in valid_questions:
            raise HTTPException(status_code=400, detail="Unknown question_id for this quiz")
        if ans.selected_option not in valid_questions[ans.question_id]:
            raise HTTPException(status_code=400, detail="Invalid option selected")
        if ans.question_id not in seen_questions:
            seen_questions.add(ans.question_id)
            if ans.selected_option == keys[ans.question_id]:
                score += 1

    max_score = attempt["max_score"]
    percentage = round((score / max_score) * 100.0, 2) if max_score > 0 else 0.0
    attempt["status"] = "completed"
    attempt["score"] = score
    attempt["percentage"] = percentage
    attempt["passed"] = percentage >= DEFAULT_PASSING_PERCENT
    return attempt


@app.get("/api/v1/attempts/{attempt_id}")
def get_attempt_result(attempt_id: int):
    attempt: Optional[dict] = ATTEMPTS.get(attempt_id)
    if attempt is None:
        raise HTTPException(status_code=404, detail="Attempt not found")
    return attempt
