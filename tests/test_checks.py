"""Rule-based check tests for numbers, dates, and negation words."""

from backend.core.checks import check_warnings, extract_numbers, is_negated


def test_number_and_date_checks():
    assert check_warnings("The bank is closed on 15 August.", "बैंक 16 अगस्त को बंद रहेगा।") == [
        "Numbers or dates differ"
    ]
    assert check_warnings("15 rupees", "१५ रुपये") == []
    assert extract_numbers("Train 12,951 at 5.30") == ["12951", "5.30"]


def test_negation_checks():
    assert is_negated("It does not work")
    assert is_negated("गर्म पानी पीने से डेंगू ठीक नहीं होता।")
    assert is_negated("dengue theek nahi hota")
    assert check_warnings("Drinking hot water cures dengue.", "गर्म पानी पीने से डेंगू ठीक नहीं होता।") == [
        "Possible negation difference"
    ]
