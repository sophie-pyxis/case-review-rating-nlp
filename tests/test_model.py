import inspect

from review_rating import model
from review_rating.synthetic import reviews


def test_products_never_sit_on_both_sides():
    train, test = model.split(reviews(2000))
    assert not set(train["product_id"]) & set(test["product_id"])


def test_the_text_model_beats_the_baseline():
    result = model.evaluate(reviews())
    baseline, text = result["always the most common rating"], result["text model"]
    assert baseline["quadratic_kappa"] == 0
    assert text["quadratic_kappa"] > 0.7
    assert text["mean_absolute_error"] < baseline["mean_absolute_error"] / 2


def test_negation_changes_the_rating():
    data = reviews()
    trained = model.build().fit(data["text"], data["rating"])
    bad, good = trained.predict(["não recomendo", "recomendo muito"])
    assert bad < 3 < good


def test_only_the_text_is_used():
    source = inspect.getsource(model.evaluate)
    assert not any(name in source for name in model.FORBIDDEN)
