from app.models.application import Application
from app.models.candidate import Candidate
from app.models.job_role import JobRole
from app.screening import service as screening_service

# Fixed AI results. Part 17.4: the Match score is the rules' weighted factors (built-in "Balanced" preset on factory
# settings), so tests compare scores with each other / with the stored breakdown rather than hard-coding them.
FAKE_MATCH_RESULT_70 = {
    "match_score": 70,
    "location_score": 70,
    "recommendation": "possible_fit",
}

FAKE_MATCH_RESULT_95 = {
    "match_score": 95,
    "location_score": 95,
    "recommendation": "strong_fit",
}


def _make_job(db_session, jd_text="Backend role needing Python.", **kwargs) -> JobRole:
    job = JobRole(title="Backend Engineer", jd_text=jd_text, **kwargs)
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)
    return job


def _make_candidate(db_session, parsed_fields=None, **kwargs) -> Candidate:
    candidate = Candidate(full_name="Jane Doe", parsed_fields=parsed_fields, **kwargs)
    db_session.add(candidate)
    db_session.commit()
    db_session.refresh(candidate)
    return candidate


def _make_application(db_session, job, candidate, **kwargs) -> Application:
    application = Application(job_role_id=job.id, candidate_id=candidate.id, **kwargs)
    db_session.add(application)
    db_session.commit()
    db_session.refresh(application)
    return application


# --- GET/PUT /screening/settings ---
# Part 17.4: the two threshold pairs (dashboard_min/max_score for auto-advance, interview_min/max_score for "Interview
# ready") became ONE company "Shortlist threshold" (0-100 Match score). Being scored always moves an application to
# Screened; the threshold decides "Above / Below shortlist threshold" (and auto-shortlisting, when switched on).


def test_get_settings_returns_the_shortlist_threshold(client):
    response = client.get("/screening/settings")
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["shortlist_threshold"] <= 100
    assert "dashboard_min_score" not in body and "interview_min_score" not in body


def test_put_settings_updates_the_shortlist_threshold(client):
    response = client.put("/screening/settings", json={"shortlist_threshold": 45})
    assert response.status_code == 200
    assert response.json()["shortlist_threshold"] == 45
    assert client.get("/screening/settings").json()["shortlist_threshold"] == 45


def test_put_settings_rejects_out_of_range_values(client):
    assert client.put("/screening/settings", json={"shortlist_threshold": -5}).status_code == 422
    assert client.put("/screening/settings", json={"shortlist_threshold": 101}).status_code == 422


def test_put_settings_rejects_the_old_threshold_pairs(client):
    # the retired pairs are not silently accepted
    assert client.put("/screening/settings", json={"dashboard_min_score": 45, "dashboard_max_score": 90}).status_code == 422


def test_get_settings_requires_auth(anonymous_client):
    response = anonymous_client.get("/screening/settings")
    assert response.status_code == 401


def test_put_settings_rejects_empty_payload(client):
    response = client.put("/screening/settings", json={})
    assert response.status_code == 422


# --- Functional: changing the threshold changes the readiness remark for a NEW upload ---


def _screen_new(client, db_session, job) -> tuple:
    candidate = _make_candidate(db_session, parsed_fields={"skills": ["Python"]})
    application = _make_application(db_session, job, candidate)
    screening_service.attempt_auto_screen(db_session, application)
    db_session.refresh(application)
    row = next(i for i in client.get("/candidates/applications", params={"job_role_id": str(job.id), "page_size": 50}).json()["items"]
               if i["application_id"] == str(application.id))
    return application, row


def test_changing_threshold_changes_interview_remarks_for_a_new_upload(client, db_session, monkeypatch):
    monkeypatch.setattr("app.screening.service.match_resume", lambda *a, **k: dict(FAKE_MATCH_RESULT_70))
    job = _make_job(db_session)

    client.put("/screening/settings", json={"shortlist_threshold": 99})
    app_a, row_a = _screen_new(client, db_session, job)
    score = int(round(float(app_a.composite_score)))
    assert score < 99
    assert row_a["interview_remarks"] == f"Below shortlist threshold (Match score {score})"

    client.put("/screening/settings", json={"shortlist_threshold": 10})
    app_b, row_b = _screen_new(client, db_session, job)
    assert app_b.composite_score == app_a.composite_score  # same AI result, same rules -> same score
    assert row_b["interview_remarks"] == f"Above shortlist threshold (Match score {score})"


def test_new_uploads_are_screened_whatever_the_threshold(client, db_session, monkeypatch):
    # Part 17.4: a low score is never left at Received -- it is Screened and shown below the threshold
    monkeypatch.setattr("app.screening.service.match_resume", lambda *a, **k: dict(FAKE_MATCH_RESULT_70))
    job = _make_job(db_session)
    for threshold in (99, 10):
        assert client.put("/screening/settings", json={"shortlist_threshold": threshold}).status_code == 200
        application, _row = _screen_new(client, db_session, job)
        assert application.status == "screened"


# --- Re-evaluate All (Part D) ---


def test_re_evaluate_all_updates_received_and_screened_but_skips_already_decided_and_on_hold(
    client, db_session, monkeypatch
):
    monkeypatch.setattr("app.screening.service.match_resume", lambda *a, **k: dict(FAKE_MATCH_RESULT_95))
    job = _make_job(db_session)

    received_candidate = _make_candidate(db_session, parsed_fields={"skills": ["Python"]})
    received_app = _make_application(db_session, job, received_candidate, status="received")

    # Already screened by an earlier, stalers run -- still screening's own territory, so a
    # re-evaluate should refresh its score even though status doesn't need to change.
    screened_candidate = _make_candidate(db_session, parsed_fields={"skills": ["Python"]})
    screened_app = _make_application(
        db_session, job, screened_candidate, status="screened", match_score=10, composite_score=10
    )

    # A human already decided on this one -- must be left completely untouched.
    decided_candidate = _make_candidate(db_session, parsed_fields={"skills": ["Python"]})
    decided_app = _make_application(
        db_session, job, decided_candidate, status="hr_selected", match_score=99, composite_score=99
    )

    # Deliberately paused -- must also be left untouched, even though it was 'received'
    # before being put on hold.
    on_hold_candidate = _make_candidate(db_session, parsed_fields={"skills": ["Python"]})
    on_hold_app = _make_application(
        db_session, job, on_hold_candidate, status="on_hold", previous_status="received"
    )

    response = client.post("/screening/re-evaluate-all")
    assert response.status_code == 200
    body = response.json()
    # This runs against the shared dev DB (see conftest.py's db_session fixture), which
    # already has its own received/screened applications outside this test's control --
    # so counts are asserted as lower bounds including at least these two, rather than
    # exact totals. The per-application outcomes below are the real assertions.
    assert body["considered"] >= 2  # at least received_app + screened_app
    assert body["updated"] >= 2

    db_session.refresh(received_app)
    db_session.refresh(screened_app)
    db_session.refresh(decided_app)
    db_session.refresh(on_hold_app)

    assert received_app.status == "screened"
    assert received_app.composite_score is not None and float(received_app.composite_score) > 10
    assert screened_app.status == "screened"
    # refreshed even though status didn't change (Part 17.4: the rules' Match score, the same for both)
    assert screened_app.composite_score == received_app.composite_score

    # Untouched -- never re-screened.
    assert decided_app.status == "hr_selected"
    assert decided_app.composite_score == 99.0
    assert on_hold_app.status == "on_hold"
    assert on_hold_app.composite_score is None


def test_re_evaluate_all_counts_not_ready_and_failed_separately(client, db_session, monkeypatch):
    from app.ai_services.resume_matcher import ResumeMatchError

    def fake_match_resume(*args, **kwargs):
        raise ResumeMatchError("boom")

    monkeypatch.setattr("app.screening.service.match_resume", fake_match_resume)
    job = _make_job(db_session)

    # No parsed_fields yet -- not ready to be screened at all.
    not_ready_candidate = _make_candidate(db_session, parsed_fields=None)
    not_ready_app = _make_application(db_session, job, not_ready_candidate, status="received")

    # Ready, but the AI call fails.
    failing_candidate = _make_candidate(db_session, parsed_fields={"skills": ["Python"]})
    failing_app = _make_application(db_session, job, failing_candidate, status="received")

    response = client.post("/screening/re-evaluate-all")
    assert response.status_code == 200
    body = response.json()
    # Same shared-dev-DB caveat as the test above -- these are lower bounds, not exact
    # totals. The real assertions are the two applications' own final state below.
    assert body["not_ready"] >= 1
    assert body["failed"] >= 1

    db_session.refresh(not_ready_app)
    db_session.refresh(failing_app)
    assert not_ready_app.status == "received"
    assert failing_app.status == "received"
