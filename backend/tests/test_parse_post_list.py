import json

from app.services.ai_service import parse_post_list


def test_extracts_array_surrounded_by_prose():
    text = 'Here you go:\n[{"title": "T1", "body": "B1", "source_url": "https://example.com/a"}]\nEnjoy!'

    assert parse_post_list(text) == [
        {"title": "T1", "body": "B1", "source_url": "https://example.com/a"}
    ]


def test_no_array_returns_empty_list():
    assert parse_post_list("Sorry, I cannot help with that.") == []


def test_malformed_entries_are_dropped_and_valid_ones_kept():
    items = [
        {"title": "Good", "body": "Valid body"},
        {"title": "Missing body"},
        {"body": "Missing title"},
        {"title": "", "body": "Empty title"},
        {"title": "Null body", "body": None},
        "just a string",
        42,
        {"title": "Also good", "body": "Another body"},
    ]

    assert parse_post_list(json.dumps(items)) == [
        {"title": "Good", "body": "Valid body"},
        {"title": "Also good", "body": "Another body"},
    ]
