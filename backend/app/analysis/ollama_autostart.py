"""M10.38: backend açılırken yerel Ollama sunucusu kapalıysa başlatır (kullanıcı isteği: oyun oynarken Ollama'yı kapatıyor).

Kurallar:
  * Yalnız YEREL adres (127.0.0.1 / localhost / ::1). Uzak bir Ollama adresi için hiçbir şey başlatılmaz.
  * Önce yoklanır (`GET /api/tags`, kısa timeout); açıksa dokunulmaz.
  * Çalıştırılabilir dosya: `OLLAMA_EXE_PATH` → PATH'teki `ollama` → Windows varsayılan kurulum yeri. Bulunamazsa yalnız log.
  * `ollama serve` arka planda, penceresiz ve backend'den bağımsız başlatılır; backend kapanınca Ollama açık kalır (kullanıcı
    kendisi kapatır). `ollama serve` model YÜKLEMEZ: model ancak analiz istendiğinde belleğe alınır, Ollama'nın kendi
    bekleme süresinden sonra boşaltılır.
  * Açılışı geciktirmemek için ayrı iş parçacığında çalışır; hata uygulamayı durdurmaz.
  * Zamanlanmış toplama (`python -m app.ingestion`) bu kodu çalıştırmaz: Ollama'yı yalnız uygulamanın kendisi başlatır.
"""
import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

import httpx

logger = logging.getLogger(__name__)

LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


def is_local(base_url: str) -> bool:
    return (urlsplit(base_url).hostname or "") in LOCAL_HOSTS


def is_running(base_url: str, timeout: float = 2.0) -> bool:
    try:
        return httpx.get(base_url.rstrip("/") + "/api/tags", timeout=timeout).status_code == 200
    except httpx.HTTPError:
        return False


def find_executable(configured: str = "") -> str | None:
    if configured:
        return configured if Path(configured).is_file() else None
    found = shutil.which("ollama")
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidate = Path(local) / "Programs" / "Ollama" / "ollama.exe"
        if candidate.is_file():
            return str(candidate)
    return None


def _launch(exe: str, base_url: str) -> None:
    parts = urlsplit(base_url)
    env = dict(os.environ, OLLAMA_HOST=f"{parts.hostname}:{parts.port or 11434}")  # ayardaki adreste dinlesin
    kwargs = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "env": env, "close_fds": True}
    if sys.platform == "win32":
        kwargs["creationflags"] = (subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
                                   | subprocess.CREATE_NEW_PROCESS_GROUP)
    else:
        kwargs["start_new_session"] = True
    subprocess.Popen([exe, "serve"], **kwargs)


def ensure_running(base_url: str, configured_exe: str = "", wait_seconds: float = 20.0, *,
                   probe=is_running, locate=find_executable, launch=_launch, sleep=time.sleep) -> str:
    """Durum döndürür: remote | already_running | not_installed | started | start_timeout | launch_failed."""
    if not is_local(base_url):
        return "remote"
    if probe(base_url):
        return "already_running"
    exe = locate(configured_exe)
    if exe is None:
        logger.warning("Ollama kapalı ve çalıştırılabilir dosyası bulunamadı; yerel model analizi kullanılamaz.")
        return "not_installed"
    try:
        launch(exe, base_url)
    except OSError as exc:
        logger.warning("Ollama başlatılamadı: %s", exc)
        return "launch_failed"
    deadline = wait_seconds
    while deadline > 0:
        sleep(1.0)
        deadline -= 1.0
        if probe(base_url):
            logger.info("Ollama başlatıldı (%s).", base_url)
            return "started"
    logger.warning("Ollama başlatıldı ama %s sn içinde yanıt vermedi.", int(wait_seconds))
    return "start_timeout"


def autostart_in_background(settings) -> None:
    """Lifespan'den çağrılır; ayar kapalıysa hiçbir şey yapmaz."""
    if not getattr(settings, "ollama_autostart", False):
        return

    def run():
        try:
            ensure_running(settings.ollama_base_url, getattr(settings, "ollama_exe_path", ""))
        except Exception:  # açılışı asla düşürme
            logger.exception("Ollama otomatik başlatma hatası")

    import threading
    threading.Thread(target=run, daemon=True, name="ollama-autostart").start()
