from dataclasses import dataclass
from typing import Dict, List, Sequence, Set


@dataclass(frozen=True)
class Question:
    question_id: int
    text: str
    options: List[str]
    multiple: bool = False


class QuizEvaluator:
    def __init__(self) -> None:
        self._questions: Dict[int, Question] = {}
        self._answer_keys: Dict[int, Set[str]] = {}

    def add_question(
        self,
        question_id: int,
        text: str,
        options: Sequence[str],
        correct_options: Sequence[str],
        multiple: bool = False,
    ) -> None:
        if question_id in self._questions:
            raise ValueError("question_id already exists")
        if not options:
            raise ValueError("options must not be empty")
        correct_set = set(correct_options)
        if not correct_set:
            raise ValueError("correct_options must not be empty")
        if not correct_set.issubset(set(options)):
            raise ValueError("correct_options must be present in options")
        if not multiple and len(correct_set) != 1:
            raise ValueError("single choice question must have exactly one correct option")

        self._questions[question_id] = Question(
            question_id=question_id,
            text=text,
            options=list(options),
            multiple=multiple,
        )
        self._answer_keys[question_id] = correct_set

    def get_public_questions(self) -> List[dict]:
        return [
            {
                "question_id": q.question_id,
                "text": q.text,
                "options": list(q.options),
                "multiple": q.multiple,
            }
            for q in self._questions.values()
        ]

    def evaluate_attempt(self, answers: Dict[int, Sequence[str]]) -> dict:
        total_score = 0.0
        max_score = float(len(self._questions))
        details = []

        for q_id, question in self._questions.items():
            correct_set = self._answer_keys[q_id]
            raw_selected = answers.get(q_id, [])
            selected_set = set(raw_selected)

            if not selected_set:
                earned = 0.0
            elif not selected_set.issubset(set(question.options)):
                raise ValueError(f"invalid option selected for question {q_id}")
            elif not question.multiple:
                earned = 1.0 if selected_set == correct_set else 0.0
            else:
                if selected_set - correct_set:
                    earned = 0.0
                else:
                    earned = round(len(selected_set & correct_set) / len(correct_set), 2)

            total_score += earned
            details.append(
                {
                    "question_id": q_id,
                    "earned": earned,
                    "max_points": 1.0,
                }
            )

        total_score = round(total_score, 2)
        percentage = round((total_score / max_score) * 100.0, 2) if max_score > 0 else 0.0

        return {
            "total_score": total_score,
            "max_score": max_score,
            "percentage": percentage,
            "details": details,
        }
