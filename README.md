# investormind94.com build source

Source for the static site on `main` (Hostinger deploys `main`). This branch is never deployed.

- `build.py`, `pages.py`, `page_home.py`: page templates and content
- `assets/`: shared CSS/JS (copied to `main/assets`)
- Build: `python3 build.py` (set `OUT` / `STAGING=1` as needed), then copy the output into `main`.
