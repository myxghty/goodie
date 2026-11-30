# Hourling

Hourling is a little website that follows the clock.in the morning and when the sun is low on the left  a plant sprouts. check it again at night and a crescent moon is crossing a starry sky while a fruit ripens on the stem. At midnight the fruit falls, turns into a seed, sinks into the hill, and the whole thing grows back the next day.

There's a clock in the corner you can drag to any time of day

## How I built it

It's the Flask app in `app.py`. the script decides the greeting within the given timeline for each part of the day and hands them to `/api/state`. Everything moving is in javaScript and svg. The sky colour is blended between a few frames using a color pallete I created; The sun and moon follow an arc with respect to time and the plant is drawn from a few shapes that grow, change colour or fall depending on the hour.

It started as a static gradient that I made to switched at fixed times. I kept pushing it further:

- the sun and moon had to actually travel left to right, not fade.
- the moon had to be a crescent.
- the main clock needed seconds.
- the plant needed leaves even when tiny.
- the plant had to look like it grows out of the hill.

so this project took a good load of time to work on and finish.

## What was hard

- **Working on the plant:** making the background, the sun and the cresent was surprisingly easier than what I initially thought but then I felt like a plant would be a nice touch so I try making it myself first it was very difficult to make it grow give it that animation so I used AI to help me in that it designed a plant well most of it I had to work onto rectifying it so that took me the longest of time.

- **Deploying:** so deploying, it wasn't as straight forward as I thought it was I thought I could directly deploy it usig flask but that wasn't possible because it ran on host which then I had to watch a vid on a tutorial to help me deploy it on vercel second time vercel crashed I couldn't figure out why and then I used AI for assistance it gave me the vercel file which I added to the repo and then it started to work

## How I used AI

I used AI quite a bit on this to assist me. It wrote the code from my descriptions. I tested it, sent screenshots of what looked wrong and I had it help me fix those. It also explained the deployment errors and how I could fix them. It also helped me write this README as this is one of my very few times writing a README

## Run it

Clone the repo, then from inside the folder:

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000. You can preview a time with `/?time=21:30` or the corner clock.

To change the messages, sky colours or time zone, look at the top of `app.py`.

Made by Shesanth M · [GitHub](https://github.com/myxghty)