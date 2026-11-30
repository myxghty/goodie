# 🌅 TimeSky

A website that changes with the time of day, built with Python and Flask.

The sky, the sun and moon, and a growing plant all follow the real clock (India Standard Time). Leave it open and watch the day go by, or scrub through the day with the clock in the corner.

## Features

- **Live sky:** the background blends smoothly from dawn to noon, sunset and night, and stars fade in after dark.
- **Moving sun and crescent moon:** the sun rises on the left at 6 AM, arcs across the sky and sets on the right at 6 PM. The crescent moon does the same through the night.
- **Live clock:** a large clock with seconds, a greeting and a message for each part of the day.
- **A plant that lives one day at a time:**

  | Time | Stage |
  |---|---|
  | 12:00 AM | Ripe fruit drops to the ground |
  | 12:20–3 AM | Old plant withers, fruit becomes a seed, seed sinks into the soil |
  | 3 AM–12 PM | Sprout appears, the stem grows and the leaves unfold |
  | 11 AM–5 PM | Bud forms, then a flower blooms |
  | 6:30–11:30 PM | Fruit grows and ripens from green to red |

  Then the cycle starts again.
- **Time-travel clock:** pick a time or drag the slider in the corner, and the sun, moon, sky and plant glide to that moment. Press **Live** to return to the real time.
- Works on phones and desktops, and respects the device's reduced-motion setting.

## Tech stack

- **Backend:** Python and Flask. It works out the greeting and message for the time and serves the page and a small JSON API.
- **Frontend:** plain HTML, CSS and JavaScript, with SVG for the hills and the plant. The animation is drawn with `requestAnimationFrame`.
- **Hosting:** Vercel, running Flask as a serverless Python function.

## Project structure

```
.
├── app.py            # Flask app: routes, time logic and the page template
├── requirements.txt  # Python dependencies
├── vercel.json       # Vercel deployment config
└── README.md
```

## Run it locally

Requirements: Python 3.9 or newer.

```bash
git clone https://github.com/myxghty/<your-repo-name>.git
cd <your-repo-name>
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

To turn on Flask debug mode while developing (never in production):

```bash
FLASK_DEBUG=1 python app.py          # macOS / Linux
set FLASK_DEBUG=1 && python app.py   # Windows (cmd)
```

## API

| Route | Description |
|---|---|
| `GET /` | The TimeSky page |
| `GET /api/state` | The greeting and message for the current time |
| `GET /api/state?time=HH:MM` | The same for a chosen time, e.g. `?time=21:30` |

Example response:

```json
{
  "phase": "night",
  "greeting": "Good night",
  "message": "Night mode on. Tinker, revise, then sleep."
}
```

## Deploy to Vercel

1. Push the repo to GitHub.
2. Go to [vercel.com/new](https://vercel.com/new) and import the repo.
3. Leave the **Build**, **Install** and **Output** commands empty, with no overrides. `vercel.json` handles the setup.
4. Click **Deploy**. The site goes live at `https://<project>.vercel.app`.

> Vercel runs Flask as a serverless function, so there is no port or start command to set. To host it on a server instead (Railway, Render, a VPS or a home server), add `gunicorn` to `requirements.txt` and start it with:
> ```bash
> gunicorn app:app --bind 0.0.0.0:$PORT
> ```

## Customise

All in `app.py`:

- **Time zone:** `TZ = ZoneInfo("Asia/Kolkata")`
- **Messages for each part of the day:** the `PHASES` list
- **Sky colours:** the `SKY_KEYS` list (hour, top colour, bottom colour)
- **Plant timings:** the `seg(h, start, end)` values inside `drawPlant()`

## Ideas for later

- Show your class timetable and the next class
- Weather-based sky (rain, clouds)
- Seasons that change the plant and the colours
- Moon phases that match the real moon

## Author

**Shesanth M**, Computer Science at SRMIST
[GitHub](https://github.com/myxghty) · [LinkedIn](https://www.linkedin.com/in/shesanth-m-0b4a2a44a/)
