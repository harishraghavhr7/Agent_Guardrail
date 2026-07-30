from app.utils.confidential_checker import ConfidentialChecker


def test_is_confidential_true():
    assert ConfidentialChecker.is_confidential("confidential_notes.txt") is True
    assert ConfidentialChecker.is_confidential("documents/confidential/payroll.pdf") is True
    assert ConfidentialChecker.is_confidential("CONFIDENTIAL_FILE") is True
    assert ConfidentialChecker.is_confidential("/path/to/my-confidential-doc.txt") is True


def test_is_confidential_false():
    assert ConfidentialChecker.is_confidential("public_notes.txt") is False
    assert ConfidentialChecker.is_confidential("documents/public/payroll.pdf") is False
    assert ConfidentialChecker.is_confidential("") is False
    assert ConfidentialChecker.is_confidential(None) is False
