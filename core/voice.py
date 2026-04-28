import logging
import os
import queue
import threading
from pathlib import Path


class VoiceEngine:
    """Async voice engine using Coqui XTTS-v2 for voice cloning.

    Behaviour:
      - Validates reference samples at init. If none, disables itself silently.
      - Worker thread (daemon) consumes a single-slot queue; new speak() drops
        any pending item and stops current playback.
      - Model is loaded lazily on the first synthesis (cache hits skip it).
      - Static phrases pass a cache_key; rendered WAVs are stored under
        cache_dir and replayed instantly on subsequent runs.
      - Any failure inside the worker is logged and swallowed; the main app
        keeps running as text-only.
    """

    def __init__(self, config: dict | None):
        self.config = config or {}
        self.enabled = bool(self.config.get("enabled", True))
        self.language = self.config.get("language", "en")
        self.reference_dir = Path(self.config.get("reference_audio_dir", "data/voice/melina"))
        self.cache_dir = Path(self.config.get("cache_dir", "data/voice/cache"))

        self._tts = None
        self._reference_wavs: list[str] = []
        self._queue: queue.Queue = queue.Queue()
        self._sentinel = object()
        self._thread: threading.Thread | None = None

        if not self.enabled:
            logging.info("Voice: disabled by config.")
            return

        if not self.reference_dir.exists():
            logging.warning(
                f"Voice: reference dir '{self.reference_dir}' does not exist; voice disabled."
            )
            self.enabled = False
            return

        self._reference_wavs = sorted(str(p) for p in self.reference_dir.glob("*.wav"))
        if not self._reference_wavs:
            logging.warning(
                f"Voice: no .wav samples found in '{self.reference_dir}'; voice disabled."
            )
            self.enabled = False
            return

        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            logging.error(f"Voice: cannot create cache dir '{self.cache_dir}': {e}")
            self.enabled = False
            return

        self._thread = threading.Thread(target=self._worker_loop, daemon=True, name="kindling-voice")
        self._thread.start()
        logging.info(
            f"Voice: enabled with {len(self._reference_wavs)} reference sample(s), language='{self.language}'."
        )

    def speak(self, text: str, cache_key: str | None = None) -> None:
        """Queue a phrase for async playback. Replaces any pending phrase."""
        if not self.enabled:
            return
        self._drain_queue()
        self._stop_playback()
        self._queue.put((text, cache_key))

    def speak_blocking(self, text: str, cache_key: str | None = None) -> None:
        """Synthesise (if needed) and play synchronously. Used for farewell."""
        if not self.enabled:
            return
        try:
            wav_path = self._get_or_render(text, cache_key)
            if wav_path is not None:
                self._play_blocking(wav_path)
        except Exception:
            logging.exception("Voice: speak_blocking failed")

    def stop(self) -> None:
        self._stop_playback()

    def shutdown(self) -> None:
        if not self.enabled or self._thread is None:
            return
        self._stop_playback()
        self._queue.put(self._sentinel)
        self._thread.join(timeout=1.0)

    # ---- internals ----

    def _drain_queue(self) -> None:
        try:
            while True:
                self._queue.get_nowait()
        except queue.Empty:
            pass

    def _stop_playback(self) -> None:
        try:
            import sounddevice as sd
            sd.stop()
        except Exception:
            pass

    def _worker_loop(self) -> None:
        while True:
            item = self._queue.get()
            if item is self._sentinel:
                return
            try:
                text, cache_key = item
                wav_path = self._get_or_render(text, cache_key)
                if wav_path is not None:
                    self._play_blocking(wav_path)
            except Exception:
                logging.exception("Voice: worker iteration failed")

    def _get_or_render(self, text: str, cache_key: str | None) -> Path | None:
        if cache_key:
            cached = self.cache_dir / f"{cache_key}.wav"
            if cached.exists():
                return cached

        self._ensure_model()
        if self._tts is None:
            return None

        out_path = self.cache_dir / (f"{cache_key}.wav" if cache_key else "_uncached.wav")
        try:
            self._tts.tts_to_file(
                text=text,
                speaker_wav=self._reference_wavs,
                language=self.language,
                file_path=str(out_path),
            )
        except Exception:
            logging.exception(f"Voice: synthesis failed for cache_key={cache_key!r}")
            return None
        return out_path

    def _ensure_model(self) -> None:
        if self._tts is not None:
            return
        try:
            logging.info(
                "Voice: loading XTTS-v2 model. First run downloads ~2GB and may take a while..."
            )
            # Auto-accept the Coqui Public Model License before importing TTS.
            # Otherwise XTTS prompts [y/n] on stdin from this worker thread and
            # competes with the main-thread input(); Kindling's prompt swallows
            # the answer and the model never finishes loading.
            os.environ.setdefault("COQUI_TOS_AGREED", "1")
            from TTS.api import TTS  # type: ignore
            self._tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", progress_bar=False)
            logging.info("Voice: model loaded.")
        except Exception:
            logging.exception("Voice: failed to load XTTS model; disabling voice.")
            self.enabled = False
            self._tts = None

    def _play_blocking(self, path: Path) -> None:
        try:
            import sounddevice as sd
            import soundfile as sf
            data, sr = sf.read(str(path))
            sd.play(data, sr)
            sd.wait()
        except Exception:
            logging.exception(f"Voice: playback failed for '{path}'")
