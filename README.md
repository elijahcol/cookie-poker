# Cookie Poker 🍪

A completely offline, kid-friendly poker-style card game using chocolate-chip cookies as **fictional in-game points**.

- No internet connection
- No real money
- No purchases or redeemable rewards
- 3 computer opponents
- Cookie-themed UI
- Texas Hold'em-style gameplay
- GitHub Actions workflow builds a Windows `.exe`

## Build locally
Install Python 3.11+, then:

```bash
pip install -r requirements.txt
python main.py
```

## Build the Windows EXE with GitHub
Push this repository to GitHub. The workflow in `.github/workflows/build.yml` builds a Windows executable automatically.

The game is intended as a casual strategy/card game, not real gambling.
