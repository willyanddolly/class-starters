# vendor: the two libraries this folder uses, copied in

Copied from npm on 2026-11-14, unchanged, so the page needs nothing from the internet.

| File | From | License | sha256 |
|---|---|---|---|
| `tone/Tone.js` | `tone@15.1.22` (`build/Tone.js`), github.com/Tonejs/Tone.js | MIT (`tone/LICENSE.md`) | `e290952fa43d9a7a780182a83c6fccf44d79cb7ae2cba102ef1f2b9d98124e22` |
| `jsfxr/sfxr.js` | `jsfxr@1.4.1`, github.com/chr15m/jsfxr | public domain (`jsfxr/UNLICENSE`) | `6095a6358e654bc3ffd55d9ccecf694f187953d78b1391ee2823a6fcb92551c5` |
| `jsfxr/riffwave.js` | `jsfxr@1.4.1` | public domain (its own header) | `ab3cea2bd157746d7b01b440a38d1eefc0c7b3bcb464b5aa80ccbd66be4daaec` |

Check them: `sha256sum tone/Tone.js jsfxr/sfxr.js jsfxr/riffwave.js`.

What we looked for before copying them in: no `eval` or `new Function`, no web addresses the code reaches out to (only links in comments), and Tone.js only fetches a sound when you give it a web address, which this kit never does (and `page.html` blocks). That's care, not a guarantee.

To use a newer version, download it yourself from the project's own page, read its license, and expect to retest: this kit was tested with these exact files.
