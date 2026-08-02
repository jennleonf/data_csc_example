import pytest
from data_cdc.transformer import calculate_age_group, transform_and_anonymize_event


def test_calculate_age_group_valid():
    # Example birthdate
    dob = "1990-04-12"
    age_group = calculate_age_group(dob)

    assert age_group is not None
    assert age_group.startswith("[") and age_group.endswith("]")
    assert "-" in age_group


def test_calculate_age_group_invalid_or_none():
    assert calculate_age_group(None) is None
    assert calculate_age_group("invalid-date-format") is None


def test_transform_insert_event_scrubs_pii():
    raw_event = {
        "uuid": "event-123",
        "source_timestamp": "2026-02-05T16:00:00Z",
        "read_timestamp": "2026-02-05T16:01:00Z",
        "source_metadata": {"change_type": "INSERT"},
        "payload": {
            "_id": "usr_9921",
            "firstname": "Taylor",
            "lastname": "Gordon",
            "email": "taylor@example.com",
            "phone": "123-456-7890",
            "birthday": "1982-04-12",
            "gender": "female",
            "address": {"street": "123 Main St",
                        "country":"Colombia"},
        },
    }

    transformed = transform_and_anonymize_event(raw_event)

    assert transformed is not None
    # Verify PII is completely absent
    assert "firstname" not in transformed
    assert "lastname" not in transformed
    assert "email" not in transformed
    assert "phone" not in transformed
    assert "address" not in transformed

    # Verify expected anonymized fields exist
    assert transformed["op_type"] == "INSERT"
    assert transformed["gender"] == "female"
    assert transformed["user_id_hash"] is not None
    assert transformed["user_id_hash"] != "usr_9921"
    assert transformed["age_group"] is not None
    assert transformed["country"] == "Colombia"


def test_transform_delete_event_handles_minimal_payload():
    raw_event = {
        "uuid": "event-456",
        "source_timestamp": "2026-02-05T16:05:00Z",
        "read_timestamp": "2026-02-05T16:06:00Z",
        "source_metadata": {"change_type": "DELETE"},
        "payload": {"_id": "usr_9921"},  # DELETE events only contain _id
    }

    transformed = transform_and_anonymize_event(raw_event)

    assert transformed is not None
    assert transformed["op_type"] == "DELETE"
    assert transformed["user_id_hash"] is not None
    assert transformed["gender"] is None
    assert transformed["age_group"] is None


def test_transform_event_missing_id():
    raw_event = {
        "uuid": "event-789",
        "source_metadata": {"change_type": "INSERT"},
        "payload": {},  # Corrupted event missing _id
    }

    assert transform_and_anonymize_event(raw_event) is None