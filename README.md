# Countdown Timer Generator

An in-house animated GIF countdown timer generator — like Sendtric, but self-hosted and free.

## How it works

- Visit the app URL → configure your date & colors → click Generate
- Copy the single `<img>` tag shown
- Paste it into any HTML block (Fermat funnels, emails, landing pages, etc.)
- Every time the image loads, the server generates a fresh animated GIF

---

## Deploy for FREE on Render.com (Recommended)

1. Push this folder to a GitHub repo
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Set these values:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`
5. Click **Deploy** — you'll get a free URL like `https://your-app.onrender.com`

---

## Deploy on Railway.app

1. Push to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Railway auto-detects Python — just add a `PORT` env variable if needed
4. Done ✓

---

## Run locally

```bash
pip install -r requirements.txt
python app.py
# → http://localhost:5000
```

---

## Embed in Fermat

After generating, you get an `<img>` tag like:

```html
<img src="https://your-app.onrender.com/timer.gif?end=1756857600000&bg=0a0a0a&fg=ffffff&box=1e1e1e&label=888888&frames=61"
     style="display:block;max-width:100%;"
     alt="Countdown Timer" />
```

Paste this into any Fermat custom HTML block. No JavaScript, no CSS needed.

---

## API Reference

`GET /timer.gif`

| Param    | Description                         | Default  |
|----------|-------------------------------------|----------|
| `end`    | Unix timestamp in milliseconds (**required**) | —        |
| `bg`     | Background color (hex, no #)        | `0a0a0a` |
| `fg`     | Digit color (hex, no #)             | `ffffff` |
| `box`    | Digit box color (hex, no #)         | `1e1e1e` |
| `label`  | Label text color (hex, no #)        | `888888` |
| `frames` | Seconds of animation (10–120)       | `61`     |
