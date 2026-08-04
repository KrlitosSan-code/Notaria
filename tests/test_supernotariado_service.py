import os
import time
from pathlib import Path

from services.supernotariado_service import SupernotariadoService


class DummyButton:
    def click(self):
        pass


class DummyButtons:
    def count(self):
        return 1

    def nth(self, index):
        return DummyButton()


class DummyPage:
    def __init__(self):
        self.timeout_used = None

    def get_by_text(self, *args, **kwargs):
        return DummyButtons()

    def wait_for_event(self, event_name, timeout=None):
        self.timeout_used = timeout
        raise TimeoutError("no download event")


def test_descargar_archivos_falls_back_to_recent_pdf(tmp_path, monkeypatch):
    service = SupernotariadoService(context=None)
    page = DummyPage()

    monkeypatch.setattr("services.supernotariado_service.DownloadsService.resolve_directory", lambda tipo: tmp_path)
    downloaded_file = tmp_path / "certificado.pdf"
    downloaded_file.write_bytes(b"%PDF-1.4")
    os.utime(downloaded_file, (time.time(), time.time()))

    result = service.descargar_archivos(page=page, escritura="1136", matriculas=["123"])

    assert page.timeout_used == 300000
    assert result == [str(tmp_path / "1136 Matricula 123.pdf")]
    assert not downloaded_file.exists()
    assert (tmp_path / "1136 Matricula 123.pdf").exists()
