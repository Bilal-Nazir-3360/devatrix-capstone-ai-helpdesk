from src.retrieval import search


def test_account_question():
    assert search("Who handles a locked account?")[0]["source"] == "account_access.md"


def test_software_question():
    results = search("Does installing software require approval?")
    assert results[0]["source"] == "software_requests.md"


def test_device_question():
    results = search("What is needed for a faulty device?")
    assert results[0]["source"] == "device_support.md"


def test_unknown_question():
    assert search("What is the cafeteria lunch menu?") == []


def test_blank_question():
    assert search("   ") == []
