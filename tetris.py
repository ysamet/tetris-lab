"""
Tetris Game

A Python implementation of the classic Tetris game using Pygame.
This module contains the main game logic, including piece movement, rotation,
collision detection, scoring, sound effects, and a high score leaderboard.

Author: Your Name
Date: Current Date
"""

import pygame
import random
import os
import sys
import json
from datetime import datetime

# Initialize game and print startup message
print("Starting Tetris game...")

# Initialize Pygame and its sound mixer
try:
    pygame.init()
    pygame.mixer.init()  # Initialize the sound mixer
    print("Pygame initialized successfully")
except Exception as e:
    print(f"Error initializing Pygame: {e}")
    sys.exit(1)

# Game Constants
SCREEN_WIDTH = 800    # Width of the game window in pixels
SCREEN_HEIGHT = 600   # Height of the game window in pixels
GRID_SIZE = 30        # Size of each grid cell in pixels
GRID_WIDTH = 10       # Number of columns in the game grid
GRID_HEIGHT = 20      # Number of rows in the game grid
PREVIEW_SIZE = 4      # Size of the preview window in grid cells

# Color Definitions (RGB values)
BLACK = (0, 0, 0)         # Black color
WHITE = (255, 255, 255)   # White color
GRAY = (128, 128, 128)    # Gray color
DARK_GRAY = (40, 40, 40)  # Dark gray for background
RED = (255, 0, 0)         # Red color
GREEN = (0, 255, 0)       # Green color
BLUE = (0, 0, 255)        # Blue color
CYAN = (0, 255, 255)      # Cyan color
MAGENTA = (255, 0, 255)   # Magenta color
YELLOW = (255, 255, 0)    # Yellow color
ORANGE = (255, 165, 0)    # Orange color

# Tetromino Shapes
# Each shape is represented as a 2D array where 1 represents a block
SHAPES = [
    [[1, 1, 1, 1]],  # I piece
    [[1, 1], [1, 1]],  # O piece
    [[1, 1, 1], [0, 1, 0]],  # T piece
    [[1, 1, 1], [1, 0, 0]],  # L piece
    [[1, 1, 1], [0, 0, 1]],  # J piece
    [[1, 1, 0], [0, 1, 1]],  # S piece
    [[0, 1, 1], [1, 1, 0]]   # Z piece
]

# Colors for each tetromino shape
SHAPE_COLORS = [CYAN, YELLOW, MAGENTA, ORANGE, BLUE, GREEN, RED]

class Tetris:
    """
    Main Tetris game class that handles all game logic and rendering.
    
    Attributes:
        screen (pygame.Surface): The game window surface
        clock (pygame.time.Clock): Game clock for controlling frame rate
        grid (list): 2D array representing the game board
        current_piece (dict): Current falling tetromino piece
        next_piece (dict): Next tetromino piece to appear
        game_over (bool): Game state flag
        score (int): Player's current score
        level (int): Current game level
        lines_cleared (int): Total number of lines cleared
        sounds (dict): Dictionary of sound effects
        key_repeat_timer (dict): Tracks timing for continuous key presses
        key_repeat_delay (int): Initial delay before key repeat in milliseconds
        key_repeat_interval (int): Interval between repeated actions in milliseconds
        high_scores (list): List of top 10 high scores with player names
    """
    
    def __init__(self):
        """
        Initialize the Tetris game.
        Sets up the game window, loads sounds, and initializes game state.
        """
        print("Creating game window...")
        try:
            # Create game window
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption("Tetris")
            print("Game window created successfully")
        except Exception as e:
            print(f"Error creating game window: {e}")
            sys.exit(1)
        
        # Load sound effects safely - don't crash if files are missing
        self.sounds = {}
        sound_files = {
            'rotate': 'C:\\Windows\\Media\\Windows Navigation Start.wav',
            'move': 'C:\\Windows\\Media\\Windows Navigation Start.wav',
            'drop': 'C:\\Windows\\Media\\Windows Balloon.wav',
            'clear': 'C:\\Windows\\Media\\Windows Ding.wav',
            'gameover': 'C:\\Windows\\Media\\Windows Critical Stop.wav'
        }
        
        for sound_name, sound_path in sound_files.items():
            try:
                if os.path.exists(sound_path):
                    self.sounds[sound_name] = pygame.mixer.Sound(sound_path)
                    self.sounds[sound_name].set_volume(0.5)
                else:
                    print(f"Warning: Sound file not found: {sound_path}")
            except Exception as e:
                print(f"Warning: Could not load sound '{sound_name}': {e}")
        
        # Load high scores
        self.high_scores = self.load_high_scores()
            
        # Initialize game state
        self.clock = pygame.time.Clock()
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()  # Initialize next piece
        self.game_over = False
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        
        # Key repeat settings
        self.key_repeat_timer = {
            pygame.K_LEFT: 0,
            pygame.K_RIGHT: 0,
            pygame.K_DOWN: 0
        }
        self.key_repeat_delay = 200  # Initial delay in milliseconds
        self.key_repeat_interval = 50  # Repeat interval in milliseconds

    def play_sound(self, sound_name):
        """
        Safely play a sound effect if it exists.
        
        Args:
            sound_name (str): Name of the sound to play
        """
        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except Exception:
                # Silently fail if sound can't be played
                pass

    def load_high_scores(self):
        """
        Load high scores from the scores.json file.
        If the file doesn't exist, create it with default scores.
        
        Returns:
            list: List of dictionaries containing high scores and player names
        """
        try:
            # Get the absolute path to the scores file
            scores_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scores.json')
            print(f"Loading scores from: {scores_path}")
            
            if os.path.exists(scores_path):
                with open(scores_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading high scores: {e}")
        
        # Default high scores if file doesn't exist or is corrupted
        default_scores = [
            {'name': 'AAA', 'score': 10000, 'date': '2024-01-01'},
            {'name': 'BBB', 'score': 9000, 'date': '2024-01-01'},
            {'name': 'CCC', 'score': 8000, 'date': '2024-01-01'},
            {'name': 'DDD', 'score': 7000, 'date': '2024-01-01'},
            {'name': 'EEE', 'score': 6000, 'date': '2024-01-01'},
            {'name': 'FFF', 'score': 5000, 'date': '2024-01-01'},
            {'name': 'GGG', 'score': 4000, 'date': '2024-01-01'},
            {'name': 'HHH', 'score': 3000, 'date': '2024-01-01'},
            {'name': 'III', 'score': 2000, 'date': '2024-01-01'},
            {'name': 'JJJ', 'score': 1000, 'date': '2024-01-01'}
        ]
        
        # Save the default scores
        self.high_scores = default_scores
        self.save_high_scores()
        return default_scores

    def save_high_scores(self):
        """
        Save the current high scores to the scores.json file.
        """
        try:
            # Get the absolute path to the scores file
            scores_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scores.json')
            print(f"Saving scores to: {scores_path}")
            
            # Ensure the directory exists
            os.makedirs(os.path.dirname(scores_path), exist_ok=True)
            
            # Save the scores
            with open(scores_path, 'w') as f:
                json.dump(self.high_scores, f)
            print("Scores saved successfully")
        except Exception as e:
            print(f"Error saving high scores: {e}")

    def is_high_score(self, score):
        """
        Check if a score qualifies for the high score list.
        
        Args:
            score (int): The score to check
            
        Returns:
            bool: True if the score is a high score, False otherwise
        """
        return len(self.high_scores) < 10 or score > self.high_scores[-1]['score']

    def add_high_score(self, name, score):
        """
        Add a new high score to the list and save it.
        
        Args:
            name (str): Player's name (4 characters)
            score (int): Player's score
        """
        # Add the new score
        self.high_scores.append({
            'name': name,
            'score': score,
            'date': datetime.now().strftime('%Y-%m-%d')
        })
        
        # Sort by score in descending order
        self.high_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Keep only top 10 scores
        self.high_scores = self.high_scores[:10]
        
        # Save the updated scores
        self.save_high_scores()

    def draw_leaderboard(self):
        """
        Draw the high score leaderboard on the screen.
        """
        # Draw leaderboard background
        leaderboard_x = GRID_WIDTH * GRID_SIZE + 200
        leaderboard_y = 150  # Moved down to avoid overlap with next piece preview
        leaderboard_width = 200
        leaderboard_height = 350  # Increased height to fit all scores with proper spacing
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (leaderboard_x, leaderboard_y, 
                         leaderboard_width, leaderboard_height))
        pygame.draw.rect(self.screen, GRAY, 
                        (leaderboard_x, leaderboard_y, 
                         leaderboard_width, leaderboard_height), 2)
        
        # Draw title
        font = pygame.font.Font(None, 36)
        title = font.render('High Scores', True, WHITE)
        self.screen.blit(title, (leaderboard_x + 50, leaderboard_y + 10))
        
        # Draw scores
        font = pygame.font.Font(None, 24)
        for i, entry in enumerate(self.high_scores):
            score_text = f"{i+1}. {entry['name']} - {entry['score']}"
            text = font.render(score_text, True, WHITE)
            self.screen.blit(text, (leaderboard_x + 10, leaderboard_y + 50 + i * 30))  # Increased spacing between scores

    def get_player_name(self):
        """
        Get the player's name for a new high score.
        
        Returns:
            str: Player's name (4 characters)
        """
        name = ""
        font = pygame.font.Font(None, 36)
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "----"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        return name.ljust(4, '-')[:4]
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    elif len(name) < 4 and event.unicode.isalnum():
                        name += event.unicode.upper()
            
            # Draw the input screen
            self.screen.fill(DARK_GRAY)
            
            # Draw prompt
            prompt = font.render("New High Score! Enter name (4 chars):", True, WHITE)
            self.screen.blit(prompt, (SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 50))
            
            # Draw current name
            name_text = font.render(name.ljust(4, '_'), True, WHITE)
            self.screen.blit(name_text, (SCREEN_WIDTH//2 - 50, SCREEN_HEIGHT//2 + 10))
            
            pygame.display.flip()
            self.clock.tick(60)

    def new_piece(self):
        """
        Create a new tetromino piece.
        
        Returns:
            dict: A dictionary containing the piece's shape, color, and position
        """
        shape = random.choice(SHAPES)
        color = SHAPE_COLORS[SHAPES.index(shape)]
        return {
            'shape': shape,
            'color': color,
            'x': GRID_WIDTH // 2 - len(shape[0]) // 2,
            'y': 0
        }

    def valid_move(self, piece, x, y):
        """
        Check if a move is valid (no collisions with walls or other pieces).
        
        Args:
            piece (dict): The piece to check
            x (int): X coordinate to check
            y (int): Y coordinate to check
            
        Returns:
            bool: True if the move is valid, False otherwise
        """
        for i, row in enumerate(piece['shape']):
            for j, cell in enumerate(row):
                if cell:
                    if (x + j < 0 or x + j >= GRID_WIDTH or
                        y + i >= GRID_HEIGHT or
                        (y + i >= 0 and self.grid[y + i][x + j])):
                        return False
        return True

    def lock_piece(self, piece):
        """
        Lock the current piece in place on the grid.
        
        Args:
            piece (dict): The piece to lock
        """
        for i, row in enumerate(piece['shape']):
            for j, cell in enumerate(row):
                if cell:
                    self.grid[piece['y'] + i][piece['x'] + j] = piece['color']
        self.play_sound('drop')

    def clear_lines(self):
        """
        Clear completed lines and update score.
        """
        lines_to_clear = []
        for i, row in enumerate(self.grid):
            if all(cell != 0 for cell in row):
                lines_to_clear.append(i)

        if lines_to_clear:
            self.play_sound('clear')
            for line in lines_to_clear:
                del self.grid[line]
                self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])

            # Update score and level
            cleared = len(lines_to_clear)
            self.lines_cleared += cleared
            self.score += cleared * 100 * self.level
            self.level = self.lines_cleared // 10 + 1

    def rotate_piece(self, piece):
        """
        Rotate the current piece 90 degrees clockwise.
        
        Args:
            piece (dict): The piece to rotate
        """
        # Transpose the shape matrix
        rotated = list(zip(*piece['shape'][::-1]))
        if self.valid_move({'shape': rotated, 'x': piece['x'], 'y': piece['y']}, piece['x'], piece['y']):
            piece['shape'] = rotated
            self.play_sound('rotate')

    def rotate_piece_counterclockwise(self, piece):
        """
        Rotate the current piece 90 degrees counter-clockwise.
        
        Args:
            piece (dict): The piece to rotate
        """
        # Reverse each row, then transpose
        rotated = list(zip(*[row[::-1] for row in piece['shape']]))
        if self.valid_move({'shape': rotated, 'x': piece['x'], 'y': piece['y']}, piece['x'], piece['y']):
            piece['shape'] = rotated
            self.play_sound('rotate')

    def draw_grid(self):
        """
        Draw the game grid and background.
        """
        # Draw background
        self.screen.fill(DARK_GRAY)
        
        # Draw border around playing area
        border_rect = pygame.Rect(0, 0, GRID_WIDTH * GRID_SIZE, GRID_HEIGHT * GRID_SIZE)
        pygame.draw.rect(self.screen, GRAY, border_rect, 2)  # 2 is the border width
        
        # Draw grid cells
        for y, row in enumerate(self.grid):
            for x, color in enumerate(row):
                if color:
                    pygame.draw.rect(self.screen, color,
                                   (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1))

    def draw_piece(self, piece):
        """
        Draw the current falling piece.
        
        Args:
            piece (dict): The piece to draw
        """
        for i, row in enumerate(piece['shape']):
            for j, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(self.screen, piece['color'],
                                   ((piece['x'] + j) * GRID_SIZE,
                                    (piece['y'] + i) * GRID_SIZE,
                                    GRID_SIZE - 1, GRID_SIZE - 1))

    def draw_score(self):
        """
        Draw the current score and level on the screen.
        """
        # Draw score and level background
        score_x = GRID_WIDTH * GRID_SIZE + 20
        score_y = 450  # Moved further down to be visible
        
        # Draw background for score and level
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (score_x, score_y, 200, 100))
        pygame.draw.rect(self.screen, GRAY, 
                        (score_x, score_y, 200, 100), 2)
        
        # Draw score and level text
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {self.score}', True, WHITE)
        level_text = font.render(f'Level: {self.level}', True, WHITE)
        self.screen.blit(score_text, (score_x + 10, score_y + 10))
        self.screen.blit(level_text, (score_x + 10, score_y + 50))

    def draw_next_piece(self):
        """
        Draw the next piece preview in the top-right corner.
        """
        # Calculate preview window position
        preview_x = GRID_WIDTH * GRID_SIZE + 20
        preview_y = 20  # Moved up to make room for leaderboard
        
        # Draw preview window background
        preview_rect = pygame.Rect(
            preview_x,
            preview_y,
            PREVIEW_SIZE * GRID_SIZE,
            PREVIEW_SIZE * GRID_SIZE
        )
        pygame.draw.rect(self.screen, DARK_GRAY, preview_rect)
        pygame.draw.rect(self.screen, GRAY, preview_rect, 2)  # Border
        
        # Draw "Next" text
        font = pygame.font.Font(None, 24)
        next_text = font.render('Next:', True, WHITE)
        self.screen.blit(next_text, (preview_x, preview_y - 20))  # Adjusted position
        
        # Calculate center position for the piece
        piece_width = len(self.next_piece['shape'][0])
        piece_height = len(self.next_piece['shape'])
        start_x = preview_x + (PREVIEW_SIZE * GRID_SIZE - piece_width * GRID_SIZE) // 2
        start_y = preview_y + (PREVIEW_SIZE * GRID_SIZE - piece_height * GRID_SIZE) // 2
        
        # Draw the next piece
        for i, row in enumerate(self.next_piece['shape']):
            for j, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(
                        self.screen,
                        self.next_piece['color'],
                        (
                            start_x + j * GRID_SIZE,
                            start_y + i * GRID_SIZE,
                            GRID_SIZE - 1,
                            GRID_SIZE - 1
                        )
                    )

    def handle_continuous_movement(self, current_time):
        """
        Handle continuous movement for held keys.
        
        Args:
            current_time (int): Current time in milliseconds
        """
        keys = pygame.key.get_pressed()
        
        # Left movement
        if keys[pygame.K_LEFT]:
            if self.key_repeat_timer[pygame.K_LEFT] == 0:
                self.key_repeat_timer[pygame.K_LEFT] = current_time + self.key_repeat_delay
            elif current_time >= self.key_repeat_timer[pygame.K_LEFT]:
                if self.valid_move(self.current_piece, self.current_piece['x'] - 1, self.current_piece['y']):
                    self.current_piece['x'] -= 1
                    self.play_sound('move')
                self.key_repeat_timer[pygame.K_LEFT] = current_time + self.key_repeat_interval
        
        # Right movement
        if keys[pygame.K_RIGHT]:
            if self.key_repeat_timer[pygame.K_RIGHT] == 0:
                self.key_repeat_timer[pygame.K_RIGHT] = current_time + self.key_repeat_delay
            elif current_time >= self.key_repeat_timer[pygame.K_RIGHT]:
                if self.valid_move(self.current_piece, self.current_piece['x'] + 1, self.current_piece['y']):
                    self.current_piece['x'] += 1
                    self.play_sound('move')
                self.key_repeat_timer[pygame.K_RIGHT] = current_time + self.key_repeat_interval
        
        # Down movement
        if keys[pygame.K_DOWN]:
            if self.key_repeat_timer[pygame.K_DOWN] == 0:
                self.key_repeat_timer[pygame.K_DOWN] = current_time + self.key_repeat_delay
            elif current_time >= self.key_repeat_timer[pygame.K_DOWN]:
                if self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y'] + 1):
                    self.current_piece['y'] += 1
                    self.play_sound('move')
                self.key_repeat_timer[pygame.K_DOWN] = current_time + self.key_repeat_interval

    def run(self):
        """
        Main game loop that handles input, updates game state, and renders the game.
        """
        while True:  # Outer loop for multiple games
            print("Starting game loop...")
            fall_time = 0
            fall_speed = 0.75  # seconds
            self.game_over = False
            self.score = 0
            self.level = 1
            self.lines_cleared = 0
            self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
            self.current_piece = self.new_piece()
            self.next_piece = self.new_piece()

            while not self.game_over:
                current_time = pygame.time.get_ticks()
                fall_time += self.clock.get_rawtime()
                self.clock.tick()

                # Handle continuous movement
                self.handle_continuous_movement(current_time)

                # Handle input events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        print("Game quit by user")
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP:
                            self.rotate_piece(self.current_piece)
                        elif event.key == pygame.K_DOWN:
                            self.rotate_piece_counterclockwise(self.current_piece)
                        elif event.key == pygame.K_LEFT:
                            if self.valid_move(self.current_piece, self.current_piece['x'] - 1, self.current_piece['y']):
                                self.current_piece['x'] -= 1
                                self.play_sound('move')
                        elif event.key == pygame.K_RIGHT:
                            if self.valid_move(self.current_piece, self.current_piece['x'] + 1, self.current_piece['y']):
                                self.current_piece['x'] += 1
                                self.play_sound('move')
                        elif event.key == pygame.K_SPACE:
                            # Hard drop
                            while self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y'] + 1):
                                self.current_piece['y'] += 1
                            self.play_sound('drop')
                        elif event.key == pygame.K_ESCAPE:
                            print("Game quit by user (ESC)")
                            return
                    elif event.type == pygame.KEYUP:
                        # Reset key repeat timer when key is released
                        if event.key in self.key_repeat_timer:
                            self.key_repeat_timer[event.key] = 0

                # Move piece down
                if fall_time >= fall_speed * 1000:
                    if self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y'] + 1):
                        self.current_piece['y'] += 1
                    else:
                        self.lock_piece(self.current_piece)
                        self.clear_lines()
                        self.current_piece = self.next_piece  # Use the next piece
                        self.next_piece = self.new_piece()    # Generate new next piece
                        if not self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y']):
                            self.game_over = True
                            self.play_sound('gameover')
                    fall_time = 0

                # Draw everything
                self.draw_grid()
                self.draw_piece(self.current_piece)
                self.draw_score()  # Draw the current score
                self.draw_next_piece()  # Draw the next piece preview
                self.draw_leaderboard()  # Draw the high score leaderboard
                pygame.display.flip()

            # Game over screen
            print("Game Over!")
            self.screen.fill(DARK_GRAY)
            
            # Check if it's a high score
            if self.is_high_score(self.score):
                name = self.get_player_name()
                self.add_high_score(name, self.score)
            
            # Draw game over text and prompt on the left side
            font = pygame.font.Font(None, 48)
            game_over_text = font.render('GAME OVER', True, WHITE)
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 4 - 100, SCREEN_HEIGHT // 2 - 100))
            
            # Draw final score
            score_text = font.render(f'Score: {self.score}', True, WHITE)
            self.screen.blit(score_text, (SCREEN_WIDTH // 4 - 100, SCREEN_HEIGHT // 2 - 50))
            
            # Draw play again prompt
            prompt_font = pygame.font.Font(None, 36)
            prompt_text = prompt_font.render('Play Again? (Y/N)', True, WHITE)
            self.screen.blit(prompt_text, (SCREEN_WIDTH // 4 - 100, SCREEN_HEIGHT // 2 + 50))
            
            # Draw leaderboard on the right side
            self.draw_leaderboard()
            
            pygame.display.flip()
            
            # Wait for player's decision
            waiting_for_input = True
            while waiting_for_input:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_y:
                            waiting_for_input = False
                            break
                        elif event.key == pygame.K_n:
                            return
                # Keep redrawing the screen while waiting for input
                pygame.display.flip()
                self.clock.tick(60)

if __name__ == '__main__':
    print("Initializing game...")
    game = Tetris()
    game.run()
    pygame.quit()
    print("Game closed") 