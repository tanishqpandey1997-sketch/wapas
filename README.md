# Wapas

**Don't let it expire. Send it back.** Wapas shows small pharmacies which medicines to return before they expire, and what they're worth.

![Wapas](docs/cover.webp)

[Website](https://wapas-app.vercel.app) · [Open the app](https://wapas-app.vercel.app/app/) · [Case study](https://www.tanisqpandey.studio/case-study/wapas/) · [Film](https://www.tanisqpandey.studio/case-study/wapas/#film)

## What it does
- Sorts stock into what will sell in time and what should go back
- Makes a return slip for each supplier in one tap
- Tracks the money you're waiting for
- Warns you what to order soon
- Works offline, in English and Hindi

## Run it
```bash
bash deploy.sh build
```
```bash
node landing/serve.mjs "$PWD/wapas-site" 5900
```
Open http://127.0.0.1:5900. There is nothing to install.

## What's inside
| Folder | What it holds |
|---|---|
| `app/` | The app, in plain HTML, CSS and JavaScript. It installs on phones and computers |
| `landing/` | The website |
| `mac/` | Swift wrapper for the Mac app |
| `packs/` | Blender scripts for the 3D medicine packs |
| `film/` | The product film, built in three.js |
| `test/` | Browser tests, which need Google Chrome on a Mac |

## Good to know
Wapas is a design concept. The medicines, suppliers and return rules in it are samples, and it hasn't been tested in a real pharmacy yet. Your list stays in your own browser.
