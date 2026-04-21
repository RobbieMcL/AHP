# iPhone Shortcuts Integration — Future Design

## Goal

Enable one-tap capture from iPhone: record a voice note or dictate a meeting reflection, and have it automatically imported into Meeting Intelligence as a new transcript ready for analysis.

## Option A — Direct HTTP POST (Simplest)

**When app is running on a local network (e.g. your home WiFi or via Tailscale):**

### Shortcut design

1. **Dictate Text** action — user speaks the transcript
2. **Get Contents of URL** action — HTTP POST to `http://<your-machine-ip>:5000/api/import`
   - Method: POST
   - Body (JSON):
     ```json
     {
       "title": "Voice Note [date]",
       "transcript": "[Dictated Text]",
       "meeting_type": "personal_debrief",
       "meeting_date": "[Current Date]",
       "tags": "voice-note,iphone"
     }
     ```
3. **Show Alert** — "Transcript saved. Open Meeting Intelligence to analyze."

### API endpoint to add (app/routes/meetings.py)

```python
@bp.route("/api/import", methods=["POST"])
def api_import():
    data = request.get_json()
    meeting = Meeting(
        title=data.get("title", f"iPhone Import {date.today()}"),
        transcript=data["transcript"],
        meeting_type=data.get("meeting_type", "personal_debrief"),
        meeting_date=date.fromisoformat(data.get("meeting_date", date.today().isoformat())),
        tags=data.get("tags", "iphone"),
    )
    db.session.add(meeting)
    db.session.commit()
    return jsonify({"id": meeting.id, "title": meeting.title}), 201
```

Add a simple shared secret via `X-API-Key` header for basic security.

### Network access options

| Method | Complexity | Notes |
|--------|-----------|-------|
| Same WiFi | Low | iPhone and Mac on same network. Use Mac's local IP. |
| Tailscale | Low | Free VPN mesh. Works anywhere. Recommended. |
| ngrok | Low | Free tunnel. Good for testing. Ephemeral URL. |
| Cloudflare Tunnel | Medium | Stable URL, free tier available. |

---

## Option B — File Drop via iCloud (No network needed)

**For offline-first use:**

### Shortcut design

1. **Dictate Text**
2. **Save File** — save to iCloud Drive → `Meeting Intelligence/Inbox/[date]-transcript.txt`
3. App runs a watcher (e.g. `watchdog` Python library) on that folder and auto-imports new files.

### Watcher implementation sketch

```python
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import os

class TranscriptHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.src_path.endswith(".txt"):
            with open(event.src_path) as f:
                transcript = f.read()
            with app.app_context():
                m = Meeting(title=os.path.basename(event.src_path), transcript=transcript, ...)
                db.session.add(m)
                db.session.commit()
            os.rename(event.src_path, event.src_path + ".imported")
```

---

## Option C — Otter.ai / Whisper Integration

**For high-quality transcription:**

1. Record meeting on iPhone with Otter.ai or TapeACall
2. Export as `.txt` or use Otter's webhook to POST to Meeting Intelligence
3. Alternatively: use OpenAI Whisper locally to transcribe `.m4a` voice notes

### Whisper import sketch

```python
# pip install openai-whisper
import whisper
model = whisper.load_model("base")  # tiny/base/small tradeoff: speed vs accuracy
result = model.transcribe("recording.m4a")
transcript = result["text"]
```

This runs entirely locally (no API cost) once the model is downloaded.

---

## Recommended Path for v1

1. **Add the JSON import API endpoint** (30 min of work)
2. **Set up Tailscale** on Mac + iPhone (free, 5 min setup)
3. **Build Shortcut**: Dictate → POST to Meeting Intelligence → alert
4. Auto-trigger analysis with the user's default profile on import

This gives a one-tap voice-to-analysis pipeline with zero cloud SaaS costs.

---

## Security Checklist for Remote Access

- [ ] Add `X-API-Key` header check to the import endpoint
- [ ] Store key in `.env` (not in code)
- [ ] Rate-limit the import endpoint (Flask-Limiter, 10 req/min)
- [ ] Add `ALLOWED_ORIGINS` env var if exposing via public tunnel
- [ ] Log all imports with source IP for audit

---

## Longer-term: Native iOS App

If usage grows, a native iOS app using SwiftUI could:
- Record and transcribe locally using Apple's `SFSpeechRecognizer`
- Sync via iCloud Documents (no server needed)
- Push to the Meeting Intelligence REST API when online
- Run local analysis using on-device models (Core ML / Phi-3 Mini)

This would make the app fully local-and-mobile with no server required at all.
