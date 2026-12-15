"""M10.38: backend açılışında yerel Ollama kapalıysa başlatılır. Gerçek süreç başlatılmaz; yoklama/başlatma taklit edilir."""
from app.analysis import ollama_autostart as oa

LOCAL = "http://127.0.0.1:11434"


def _run(base=LOCAL, running_after=1, exe="C:/x/ollama.exe", launch_error=None, wait=5.0):
    calls = {"probe": 0, "launch": []}

    def probe(url):
        calls["probe"] += 1
        return running_after is not None and calls["probe"] > running_after

    def launch(path, url):
        if launch_error:
            raise launch_error
        calls["launch"].append((path, url))

    status = oa.ensure_running(base, "", wait, probe=probe, locate=lambda _c: exe, launch=launch, sleep=lambda _s: None)
    return status, calls


def test_already_running_is_left_alone():
    status, calls = _run(running_after=0)
    assert status == "already_running" and calls["launch"] == []


def test_stopped_server_is_started_and_waited_for():
    status, calls = _run(running_after=3)
    assert status == "started" and calls["launch"] == [("C:/x/ollama.exe", LOCAL)]


def test_remote_address_is_never_started():
    status, calls = _run(base="http://gpu-box.lan:11434")
    assert status == "remote" and calls["probe"] == 0 and calls["launch"] == []


def test_missing_executable_only_logs(caplog):
    status, calls = _run(exe=None)
    assert status == "not_installed" and calls["launch"] == []
    assert "bulunamadı" in caplog.text


def test_launch_error_and_timeout_do_not_raise():
    assert _run(launch_error=OSError("erişim reddedildi"))[0] == "launch_failed"
    assert _run(running_after=None, wait=3.0)[0] == "start_timeout"


def test_is_local():
    assert oa.is_local("http://localhost:11434") and oa.is_local(LOCAL) and oa.is_local("http://[::1]:11434")
    assert not oa.is_local("http://10.0.0.5:11434")


def test_configured_path_must_exist(tmp_path):
    exe = tmp_path / "ollama.exe"
    assert oa.find_executable(str(exe)) is None
    exe.write_bytes(b"")
    assert oa.find_executable(str(exe)) == str(exe)


def test_background_autostart_respects_setting(monkeypatch):
    # Uygulama açılışı (lifespan) burada çalıştırılmaz: gerçek veritabanına dokunurdu. Açılışın bu fonksiyonu çağırdığı
    # aşağıdaki kaynak denetimiyle doğrulanır.
    import threading
    from types import SimpleNamespace

    started, threads = [], []
    monkeypatch.setattr(oa, "ensure_running", lambda *a, **k: started.append(a) or "started")

    class FakeThread:
        def __init__(self, target, **_k):
            threads.append(target)

        def start(self):
            pass

    monkeypatch.setattr(threading, "Thread", FakeThread)
    oa.autostart_in_background(SimpleNamespace(ollama_autostart=False, ollama_base_url=LOCAL, ollama_exe_path=""))
    assert threads == []
    oa.autostart_in_background(SimpleNamespace(ollama_autostart=True, ollama_base_url=LOCAL, ollama_exe_path=""))
    threads[0]()
    assert started == [(LOCAL, "")]


def test_lifespan_calls_autostart():
    import inspect

    from app import main
    assert "ollama_autostart.autostart_in_background(settings)" in inspect.getsource(main.lifespan)
