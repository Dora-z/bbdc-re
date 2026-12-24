import pytest

from bbdc.client import BBDCClient, BBDCError
from bbdc.session import Session

COMMON = {"type", "app_id", "udid", "umid", "version", "channel", "device",
          "timestamp", "timezone", "pad", "token"}


def test_official_sms_request_shapes():
    s = Session.default_guest()
    c = BBDCClient(s)
    # Captured from the official client: send-code request omits user_id.
    send = c._base_params("2/sms/send/by-login", {"phone_number": "10000000000"},
                          omit_fields=("user_id",))
    assert set(send) == COMMON | {"phone_number"}
    assert "user_id" not in send and send["token"] == s.token
    # Login request uses user_id=0 and the guest token.
    login = c._base_params(
        "2/login/by-sms", {"phone_number": "10000000000", "sms_code": "888888", "user_id": "0"}
    )
    assert set(login) == COMMON | {"phone_number", "sms_code", "user_id"}
    assert login["user_id"] == "0" and login["token"] == s.token


@pytest.fixture(autouse=True)
def no_disk_session(monkeypatch):
    monkeypatch.setattr(Session, "save", lambda self, path=None: None)


def test_login_result_extracts_nested_user_and_token():
    s = Session.default_guest()
    old = (s.token, s.secret)
    c = BBDCClient(s)
    body = {
        "user": {"id": 4242, "name": "小明", "phone": "13800138000"},
        "auth": {"user_token": "new-token", "user_secret": "new-secret"},
        "new_user": True,
    }
    info = c._apply_login_session(body, old, {})
    assert info["user_id"] == "4242"
    assert s.token == "new-token" and s.secret == "new-secret"
    assert s.user_id == "4242" and s.account_name == "小明"
    assert s.phone == "13800138000" and s.label == "手机号验证码登录"


def test_login_result_accepts_flat_and_rotated_security():
    s = Session.default_guest()
    old = (s.token, s.secret)
    c = BBDCClient(s)
    info = c._apply_login_session(
        {"user_id": 9, "user_token": "t9", "user_secret": "s9"}, old, {}
    )
    assert info["user_id"] == "9" and s.token == "t9" and s.secret == "s9"
    # CoolHttpClientV3 rotates token/secret before the body is parsed.
    s2 = Session.default_guest()
    old2 = (s2.token, s2.secret)
    c2 = BBDCClient(s2)
    s2.token, s2.secret = "rotated-token", "rotated-secret"
    info2 = c2._apply_login_session({"user_id": 77}, old2, {})
    assert info2["user_id"] == "77" and s2.token == "rotated-token"


def test_login_result_rejects_guest_credentials_or_missing_fields():
    s = Session.default_guest()
    c = BBDCClient(s)
    before = (s.token, s.secret)
    # A success envelope that only repeats unchanged guest credentials is not a login.
    with pytest.raises(BBDCError) as e:
        c._apply_login_session({}, before, {"v3_security": {"token": s.token, "secret": s.secret}})
    assert e.value.code == "login_parse"
    assert (s.token, s.secret, s.user_id) == (before[0], before[1], "9999")
    # Only one of token/secret present is not enough.
    with pytest.raises(BBDCError) as e:
        c._apply_login_session({"token": "only-token", "user_id": 1}, before, {})
    assert e.value.code == "login_parse"
