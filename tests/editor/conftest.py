"""Изолирует служебные данные редактора от пользовательского профиля."""

import pytest


@pytest.fixture(autouse=True)
def editor_data_home(tmp_path, monkeypatch):
    """Направляет запись служебных файлов в каталог текущего теста."""
    root = tmp_path / "app-data"
    monkeypatch.setenv("LOCALAPPDATA", str(root))
    monkeypatch.setenv("XDG_STATE_HOME", str(root))
