import pytest
from quiz_checker import QuizEvaluator


def build_sample_evaluator() -> QuizEvaluator:
    evaluator = QuizEvaluator()
    evaluator.add_question(
        question_id=1,
        text="Какой тип данных в Python неизменяемый?",
        options=["list", "dict", "tuple", "set"],
        correct_options=["tuple"],
        multiple=False,
    )
    evaluator.add_question(
        question_id=2,
        text="Выберите встроенные числовые типы в Python",
        options=["int", "float", "str", "list"],
        correct_options=["int", "float"],
        multiple=True,
    )
    return evaluator


def test_all_answers_correct():
    evaluator = build_sample_evaluator()
    result = evaluator.evaluate_attempt({1: ["tuple"], 2: ["int", "float"]})
    assert result["total_score"] == 2.0
    assert result["max_score"] == 2.0
    assert result["percentage"] == 100.0


def test_all_answers_wrong():
    evaluator = build_sample_evaluator()
    result = evaluator.evaluate_attempt({1: ["list"], 2: ["str", "list"]})
    assert result["total_score"] == 0.0
    assert result["max_score"] == 2.0
    assert result["percentage"] == 0.0


def test_empty_attempt():
    evaluator = build_sample_evaluator()
    result = evaluator.evaluate_attempt({})
    assert result["total_score"] == 0.0
    assert result["max_score"] == 2.0
    assert result["percentage"] == 0.0


def test_partial_credit_multiple_choice():
    evaluator = build_sample_evaluator()
    result = evaluator.evaluate_attempt({1: ["tuple"], 2: ["int"]})
    assert result["total_score"] == 1.5
    assert result["percentage"] == 75.0


def test_partial_credit_penalizes_wrong_option():
    evaluator = build_sample_evaluator()
    result = evaluator.evaluate_attempt({1: ["tuple"], 2: ["int", "str"]})
    assert result["total_score"] == 1.0
    assert result["percentage"] == 50.0


def test_public_questions_do_not_leak_correct_answers():
    evaluator = build_sample_evaluator()
    public_data = evaluator.get_public_questions()
    assert len(public_data) == 2
    for item in public_data:
        assert "correct_options" not in item
        assert "_answer_keys" not in item
        assert set(item.keys()) == {"question_id", "text", "options", "multiple"}


def test_invalid_option_raises_error():
    evaluator = build_sample_evaluator()
    with pytest.raises(ValueError, match="invalid option"):
        evaluator.evaluate_attempt({1: ["non_existent_option"]})
