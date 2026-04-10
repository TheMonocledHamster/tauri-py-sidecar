# Portfolio Desk

Sample desktop portfolio dashboard built with Tauri, React, and a bundled Python Polars sidecar.

## Architecture

- `src/`: React + TypeScript dashboard UI
- `src-tauri/`: minimal Tauri host and bundling config
- `backend-python/`: Python analytics sidecar using Polars
- `sample-data/`: bundled demo portfolio data
- `scripts/build_sidecar.py`: freezes the Python backend and copies the executable into Tauri's sidecar directory

The frontend uses Tauri's shell plugin to execute the bundled sidecar as a one-shot JSON command per view request. This keeps the Rust layer thin while preserving the packaging model needed for all-in-one desktop bundles.

## Local setup

1. Install Node.js 20+ and a package manager compatible with `npm`.
2. Install Python 3.11+.
3. Install frontend dependencies:

```bash
npm install
```

4. Install backend dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ./backend-python[dev]
```

5. Run the web UI only:

```bash
npm run dev
```

6. Run the backend smoke test:

```bash
npm run backend:dev
```

7. Run Python tests:

```bash
npm run backend:test
```

## Packaging

Build the Python sidecar first:

```bash
npm run sidecar:build
```

That places the platform-specific executable into `src-tauri/binaries/`, which Tauri bundles as an external sidecar.

Then build the desktop app:

```bash
npm run tauri:build
```

## Notes

- The checked-in repo contains the full scaffold, but this environment did not have Node.js or Polars installed, so dependency installation and runtime verification still need to be completed locally.
- `scripts/build_sidecar.py` currently uses PyInstaller `--onefile` because it maps cleanly to Tauri `externalBin`. If Polars packaging needs a less aggressive layout on a target OS, the next step is to switch that platform to a resource-backed directory bundle instead of `externalBin`.
