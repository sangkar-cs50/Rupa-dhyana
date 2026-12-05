# Rūpa Dhyāna: Gaṇapati

A small web app for the 32 forms of Gaṇapati: chant each dhyāna verse with a repeating video, copy the drawing with an adjustable grid, follow the proportion chart and colour it using the guide. It installs to a phone's home screen and works offline.

## Adding a form

Every page is drawn from `data/forms.json`. To complete a form:

1. Put its drawing in `images/drawings/<id>.png` and, optionally, a coloured version in `images/coloured/<id>.jpg`.
2. Fill in its entry in `data/forms.json`, using `bala-ganapati` as the model, and set `"status": "complete"`.
3. To use a section of the 32-verse video, set `video.youtube` to `1hR8uC7DzDM` with `start` and `end` in seconds.
4. Bump `CACHE` in `sw.js` (for example `v2`) so installed copies pick up the change.

## Source

Verses, drawings, proportion charts and iconographic notes come from *Rūpa Dhyāna Ratnāvaḷi*, ed. S.M. Ganapati Sthapati, trans. Sri Durisheti Venkata Ramacharyulu (Tirumala Tirupati Devasthanams, 2005).
