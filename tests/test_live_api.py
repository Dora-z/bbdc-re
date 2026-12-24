import os
import pytest

from bbdc import BBDCClient, Session
from bbdc.protocol import generate_sign

@pytest.mark.skipif(os.environ.get("BBDC_LIVE") != "1", reason="set BBDC_LIVE=1 to hit the live API")
def test_live_guest_wordbook_catalogue():
    c = BBDCClient(Session.default_guest())
    data = c.get_guest_wordbooks()
    assert isinstance(data, dict)
    assert len(data.get("books", [])) > 100
    book = data["books"][0]
    assert book.get("code") and book.get("name")
    assert any(b.get("code") == "HZBCET4" for b in data["books"])


@pytest.mark.skipif(os.environ.get("BBDC_LIVE") != "1", reason="set BBDC_LIVE=1 to hit the live API")
def test_live_studyplan_requires_book_context():
    c = BBDCClient(Session.default_guest())
    plan = c.get_studyplan(843, 0)
    assert isinstance(plan, dict) and "studyplan" in plan
    assert plan["studyplan"]["mainbook_id"] == 843
    assert plan["studyplan"]["mainbook_daily_learn"] >= 1


@pytest.mark.skipif(os.environ.get("BBDC_LIVE") != "1", reason="set BBDC_LIVE=1 to hit the live API")
def test_live_wordbook_dashboard_and_progress_lookup():
    c = BBDCClient(Session.default_guest())
    wb = c.get_wordbook("HZBCET4")
    assert isinstance(wb, dict) and wb["wordbook"]["code"] == "HZBCET4"
    dash = c.get_dashboard()
    assert isinstance(dash, dict) and "learn" in dash
    prog = c.get_user_stat_process([1, 2])
    assert isinstance(prog, dict) and "list" in prog


@pytest.mark.skipif(os.environ.get("BBDC_LIVE") != "1", reason="set BBDC_LIVE=1 to hit the live API")
def test_live_upgrades_and_sushua_sync():
    c = BBDCClient(Session.default_guest())
    upgrades = c.get_wordbook_upgrades([("HZBCET4", 3)])
    assert isinstance(upgrades, dict) and "upgrades" in upgrades
    res = c.sync_sushua_process([])
    assert isinstance(res, dict) and "diff" in res
