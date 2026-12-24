# johnkimrealtor-site

This repository is **public** and is served at https://johnkimrealtor.com.

- `r/` holds home value reports shared by link. Never commit a client's name, house number or unit number there.
  Before every commit that touches `r/`, run `python3 tools/mask_reports.py`, then `python3 tools/mask_reports.py --check`.
- Live branch: `main-and-/-(root)`.
- `index.html` is patched in place (data is inlined as `window.JK_DATA`); `build/` is an old source, don't rebuild from it.
