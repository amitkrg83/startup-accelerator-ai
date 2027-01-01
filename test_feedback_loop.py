from workflows.review_nodes import route_after_review


def test_approved_pitch():

    state = {
        "review_status": "APPROVED",
        "revision_count": 0,
        "max_revisions": 2
    }

    assert route_after_review(state) == "approved"


def test_revision_required():

    state = {
        "review_status": "REVISION_REQUIRED",
        "revision_count": 0,
        "max_revisions": 2
    }

    assert route_after_review(state) == "revise"


def test_second_revision():

    state = {
        "review_status": "REVISION_REQUIRED",
        "revision_count": 1,
        "max_revisions": 2
    }

    assert route_after_review(state) == "revise"


def test_revision_limit():

    state = {
        "review_status": "REVISION_REQUIRED",
        "revision_count": 2,
        "max_revisions": 2
    }

    assert route_after_review(state) == "manual_review"


def test_approved_after_revision():

    state = {
        "review_status": "APPROVED",
        "revision_count": 2,
        "max_revisions": 2
    }

    assert route_after_review(state) == "approved"