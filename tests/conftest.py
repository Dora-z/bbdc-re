import pytest
import werkzeug

if not hasattr(werkzeug, "__version__"):
    werkzeug.__version__ = "3.0.0"

import bbdc.app as app_module
from bbdc.session import Session
from bbdc.store import LocalStore


@pytest.fixture
def web(tmp_path, monkeypatch):
    store = LocalStore(tmp_path / "p.sqlite3")
    monkeypatch.setattr(app_module, "LocalStore", lambda: store)
    monkeypatch.setattr(Session, "load_or_guest", classmethod(lambda cls, path=None: cls.default_guest()))
    monkeypatch.setattr(Session, "save", lambda self, path=None: None)
    flask_app = app_module.create_app()
    flask_app.config.update(TESTING=True)
    return flask_app.test_client(), store
