import pygame
import random
import heapq
from typing import List, Tuple, Dict, Set, Optional, Union
import math
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_SIZE = 800
DEFAULT_GRID_SIZE = 20  # Default grid size if not specified
WALL = 1
PATH = 0
PLAYER = 2
GOAL = 3

# Get grid size from user
def get_grid_size():
    pygame.init()
    screen = pygame.display.set_mode((400, 200))
    pygame.display.set_caption("Maze Game Setup")
    font = pygame.font.Font(None, 36)
    input_text = ""
    active = True

    while active:
        screen.fill((255, 255, 255))
        text_surface = font.render("Enter grid size (10-50): " + input_text, True, (0, 0, 0))
        screen.blit(text_surface, (20, 80))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    try:
                        size = int(input_text)
                        if 10 <= size <= 50:
                            return size
                        else:
                            input_text = ""  # Reset if out of range
                    except ValueError:
                        input_text = ""  # Reset if not a number
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                elif event.unicode.isdigit():
                    input_text += event.unicode
        
        pygame.display.flip()
    
    return DEFAULT_GRID_SIZE  # Default if window closed

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (200, 200, 200)
PURPLE = (128, 0, 128)

class Node:
    def __init__(self, position: Tuple[int, int], parent=None):
        self.position = position
        self.parent = parent
        self.g = 0  # Cost from start to current node
        self.h = 0  # Heuristic (estimated cost from current to goal)
        self.f = 0  # Total cost (g + h)
    
    def __eq__(self, other):
        return self.position == other.position
    
    def __lt__(self, other):
        return self.f < other.f

class MazeGame:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.cell_size = WINDOW_SIZE // grid_size
        self.screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE + 40))  # Extra space for info
        pygame.display.set_caption("Maze Game with A* Pathfinding")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.grid = self.generate_maze()
        self.player_pos = (1, 1)
        self.goal_pos = (self.grid_size - 2, self.grid_size - 2)
        self.path = []
        self.running = True
        self.show_path = False
        self.path_length = 0
        self.grid[self.player_pos[1]][self.player_pos[0]] = PLAYER
        self.grid[self.goal_pos[1]][self.goal_pos[0]] = GOAL

    def generate_maze(self) -> List[List[int]]:
        # Create a grid filled with walls
        grid = [[WALL for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        # Start with a grid of paths
        for y in range(1, self.grid_size - 1):
            for x in range(1, self.grid_size - 1):
                if random.random() > 0.3:  # 70% chance of being a path
                    grid[y][x] = PATH
        
        # Ensure start and end points are clear
        grid[1][1] = PATH
        grid[self.grid_size-2][self.grid_size-2] = PATH
        
        return grid

    def draw(self):
        self.screen.fill(WHITE)
        
        # Draw grid
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                rect = pygame.Rect(x * self.cell_size, y * self.cell_size, 
                                 self.cell_size, self.cell_size)
                if self.grid[y][x] == WALL:
                    pygame.draw.rect(self.screen, BLACK, rect)
                elif (x, y) == self.player_pos:
                    pygame.draw.rect(self.screen, BLUE, rect)
                elif (x, y) == self.goal_pos:
                    pygame.draw.rect(self.screen, GREEN, rect)
                else:
                    pygame.draw.rect(self.screen, WHITE, rect)
                
                # Draw grid lines
                pygame.draw.rect(self.screen, GRAY, rect, 1)
        
        # Draw path if enabled
        if self.show_path and hasattr(self, 'path') and self.path:
            for x, y in self.path:
                # Only draw path cells that are not the player or goal
                if (x, y) != self.player_pos and (x, y) != self.goal_pos:
                    # Create a slightly smaller rectangle for the path fill
                    margin = self.cell_size // 4
                    path_rect = pygame.Rect(
                        x * self.cell_size + margin,
                        y * self.cell_size + margin,
                        self.cell_size - 2 * margin,
                        self.cell_size - 2 * margin
                    )
                    # Fill the path cell with purple
                    pygame.draw.rect(self.screen, PURPLE, path_rect)
                    # Draw a border around the path cell
                    pygame.draw.rect(self.screen, (200, 100, 255), path_rect, 1)
        
        # Draw info panel
        info_rect = pygame.Rect(0, WINDOW_SIZE, WINDOW_SIZE, 40)
        pygame.draw.rect(self.screen, WHITE, info_rect)
        pygame.draw.line(self.screen, GRAY, (0, WINDOW_SIZE), (WINDOW_SIZE, WINDOW_SIZE), 2)
        
        # Show path length if path is displayed
        if self.show_path and self.path:
            path_text = f"Path length: {self.path_length - 1} blocks"
            text_surface = self.font.render(path_text, True, BLACK)
            self.screen.blit(text_surface, (10, WINDOW_SIZE + 10))
        
        # Show controls
        controls = "Arrow Keys: Move | P: Toggle Path | R: Reset"
        controls_surface = self.font.render(controls, True, BLACK)
        self.screen.blit(controls_surface, (WINDOW_SIZE - 400, WINDOW_SIZE + 10))
        
        pygame.display.flip()

    def get_neighbors(self, pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        x, y = pos
        neighbors = []
        
        # Check all four directions
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                if self.grid[ny][nx] != WALL:  # Only consider non-wall cells
                    neighbors.append((nx, ny))
        
        return neighbors

    def heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        # Manhattan distance
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def a_star_search(self) -> List[Tuple[int, int]]:
        self.path_length = 0  # Reset path length
        if not hasattr(self, 'grid_size'):
            self.grid_size = 20  # Default grid size if not set
        
        # Make sure we have valid start and end points
        if (not (0 <= self.player_pos[0] < self.grid_size) or 
            not (0 <= self.player_pos[1] < self.grid_size) or
            not (0 <= self.goal_pos[0] < self.grid_size) or 
            not (0 <= self.goal_pos[1] < self.grid_size)):
            print("Invalid player or goal position!")
            return []
        # Create start and end nodes
        start_node = Node(self.player_pos)
        end_node = Node(self.goal_pos)
        
        # Initialize both open and closed lists
        open_list = []
        closed_list = set()
        
        # Add the start node
        heapq.heappush(open_list, (0, start_node))
        
        # Dictionary to keep track of nodes and their costs
        open_set = {start_node.position: start_node}
        
        while open_list:
            # Get the current node with the lowest f score
            current_node = heapq.heappop(open_list)[1]
            
            # If we found the goal
            if current_node.position == end_node.position:
                # Reconstruct the path
                path = []
                current = current_node
                while current is not None:
                    path.append(current.position)
                    current = current.parent
                self.path_length = len(path)  # Update path length
                return path[::-1]  # Return reversed path
            
            # Generate children
            for neighbor_pos in self.get_neighbors(current_node.position):
                # Create a new node
                neighbor = Node(neighbor_pos, current_node)
                
                # Skip if already in closed list
                if neighbor_pos in closed_list:
                    continue
                
                # Calculate g, h, and f values
                neighbor.g = current_node.g + 1
                neighbor.h = self.heuristic(neighbor.position, end_node.position)
                neighbor.f = neighbor.g + neighbor.h
                
                # Check if neighbor is already in open list and has a lower f value
                if neighbor_pos in open_set:
                    existing_node = open_set[neighbor_pos]
                    if neighbor.g > existing_node.g:
                        continue
                
                # Add to open list
                heapq.heappush(open_list, (neighbor.f, neighbor))
                open_set[neighbor_pos] = neighbor
            
            # Add current node to closed list
            closed_list.add(current_node.position)
        
        return []  # No path found

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                print(f"Key pressed: {pygame.key.name(event.key)}")  # Debug print
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_p:
                    print("P key detected")  # Debug print
                    self.show_path = not self.show_path
                    print(f"show_path set to: {self.show_path}")  # Debug print
                    if self.show_path:
                        print("Calculating path...")  # Debug print
                        self.path = self.a_star_search()
                        print(f"Path found with {len(self.path)} points")  # Debug print
                elif event.key == pygame.K_r:
                    # Reset game with same grid size
                    grid_size = self.grid_size
                    self.__init__(grid_size)
                    return  # Skip the rest of the function to avoid movement
                
                # Player movement
                dx, dy = 0, 0
                if event.key == pygame.K_UP:
                    dy = -1
                elif event.key == pygame.K_DOWN:
                    dy = 1
                elif event.key == pygame.K_LEFT:
                    dx = -1
                elif event.key == pygame.K_RIGHT:
                    dx = 1
                
                new_x, new_y = self.player_pos[0] + dx, self.player_pos[1] + dy
                if (0 <= new_x < self.grid_size and 0 <= new_y < self.grid_size and 
                    self.grid[new_y][new_x] != WALL):
                    self.grid[self.player_pos[1]][self.player_pos[0]] = PATH
                    self.player_pos = (new_x, new_y)
                    self.grid[new_y][new_x] = PLAYER
                    
                    # Check if player reached the goal
                    if self.player_pos == self.goal_pos:
                        print("Congratulations! You reached the goal!")
    
    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    grid_size = get_grid_size()
    game = MazeGame(grid_size)
    game.run()
