# The OkayTux website

    python3 site/build.py

builds it into `_site/`. Open `_site/index.html`, no server is needed.

- The version, the penguin's drawing (`extension/penguin.js`), the voices, the logo and the screenshots come from the app.
- `PUBLISHED` in `build.py` says whether the repository is open. If it is `False`, the page says so and hides the links to it.
- The page is written in Turkish; the English words are in `EN` and `W.en` in `site.js`.
- `ses/` has the replies of the demos, made with Piper: Turkish with `tr_TR-dfki-medium` (CC BY-NC-SA 4.0, not for
  commercial use), English with `en_US-ljspeech-medium` (public domain).
- `fonts/` has Gabarito and Atkinson Hyperlegible Next and Mono under the SIL Open Font License (`OFL.txt`).

## Publishing

It is at https://okaytux.abdullahnil.com. Cloudflare (Workers Builds) builds and deploys it on every push to `main`, in the
folder `site/`: `python3 build.py`, then `npx cf deploy ../_site`. The address is in `cloudflare.config.ts`.
