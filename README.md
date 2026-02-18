# Tetris Game

A Python implementation of the classic Tetris game using Pygame.

## Features

- Classic Tetris gameplay
- Score tracking and level progression
- Sound effects using Windows system sounds
- Dark theme with visible grid boundaries
- Smooth controls and piece movement
- Continuous movement for arrow keys (hold to move)

## Requirements

- Python 3.x
- Pygame 2.5.2 or later

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Play

### Controls

- **Left Arrow**: Move piece left (hold for continuous movement)
- **Right Arrow**: Move piece right (hold for continuous movement)
- **Down Arrow**: Move piece down faster (hold for continuous movement)
- **Up Arrow**: Rotate piece
- **Space**: Hard drop (instantly drop the piece)
- **ESC**: Quit game

### Movement Details

- Arrow keys can be held down for continuous movement
- Initial delay: 200ms before continuous movement starts
- Repeat interval: 50ms between movements
- Movement speed increases with game level

### Game Rules

1. Pieces fall from the top of the screen
2. Move and rotate pieces to create complete horizontal lines
3. When a line is complete, it disappears and you earn points
4. The game ends when pieces stack up to the top of the screen
5. Game speed increases as you clear more lines

### Scoring

- Clearing 1 line: 100 points × current level
- Clearing 2 lines: 200 points × current level
- Clearing 3 lines: 300 points × current level
- Clearing 4 lines: 400 points × current level

### Level Progression

- Level increases every 10 lines cleared
- Game speed increases with each level

## Sound Effects

The game uses Windows system sounds for various actions:

- **Move/Rotate**: Windows Navigation Start sound
- **Drop**: Windows Balloon sound
- **Clear Lines**: Windows Ding sound
- **Game Over**: Windows Critical Stop sound

## Code Structure

The game is implemented in a single Python file (`tetris.py`) with the following main components:

### Constants

- `SCREEN_WIDTH`, `SCREEN_HEIGHT`: Game window dimensions
- `GRID_SIZE`: Size of each grid cell
- `GRID_WIDTH`, `GRID_HEIGHT`: Grid dimensions
- Color definitions for pieces and background
- Tetromino shape definitions

### Tetris Class

Main game class that handles:
- Game initialization and window setup
- Piece movement and rotation
- Collision detection
- Line clearing and scoring
- Game rendering
- Sound effects
- Continuous key movement

### Key Methods

- `new_piece()`: Creates a new tetromino piece
- `valid_move()`: Checks if a move is valid
- `lock_piece()`: Locks a piece in place
- `clear_lines()`: Clears completed lines
- `rotate_piece()`: Rotates the current piece
- `draw_grid()`: Draws the game grid
- `draw_piece()`: Draws the current piece
- `draw_score()`: Displays score and level
- `handle_continuous_movement()`: Manages continuous key presses
- `run()`: Main game loop

## Running the Game

To start the game, run:
```bash
python tetris.py
```

## Future Improvements

Potential enhancements for future versions:
1. Next piece preview
2. High score tracking
3. Pause functionality
4. Customizable controls
5. Different game modes
6. Custom themes and colors
7. Adjustable key repeat settings

## License

This project is open source and available under the MIT License.

## Author

Your Name 