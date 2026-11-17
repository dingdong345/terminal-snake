# Terminal Snake

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/dingdong345/terminal-snake.git
cd terminal-snake
```

Python 3 is required. No extra packages need to be installed.

## Run in the terminal

Run the game with:

```bash
python3 snake.py
```

Use **arrow keys** or **WASD** to move. Choose **Batch Collect** for 8 apples
at a time; collecting all 8 starts the next batch, and the HUD shows how many
batches you have completed. After 4 completed batches, a larger blue bonus ball
appears for 15 seconds. Choose **Classic** for one
apple at a time; every 10 points it creates a bonus. Both bonuses are worth 5 points. Press **M** during a game to return to the
main menu, or **Q**/**Esc** to quit. After losing, press **R** to restart.

## Run in a browser

Open `index.html` directly in a browser, or start a local web server:

```bash
python3 -m http.server
```

Then visit <http://localhost:8000>. Use **arrow keys** or **WASD** to move.
