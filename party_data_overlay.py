import os
import sys
import pygame
from PIL import Image, ImageSequence

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
EVENT_PATH = "events.txt"
BACKGROUND_IMAGE_PATH = "background.png"
EXPLOSION_GIF_PATH = "explosion-boom.gif"
EXPLOSION_SOUND_PATH = "explosion.wav"
ICON_DIR = "MiniIcons"
ERROR_ICON_PATH = os.path.join(ICON_DIR, "error.png")
FPS = 60

# Configuration
# Party Display
PARTY_START_X = 200
PARTY_START_Y = 150
PARTY_SPACING_X = 25
FAINTED_ALPHA = 96

# Background
BASE_COLOR = (0, 0, 0)
BACKGROUND_POS = (150, 50)
BACKGROUND_SCALE = 0.3
BACKGROUND_FADE_SPEED = 0.1
BACKGROUND_DEATH_ALPHA_MULTIPLIER = 32

# Explosion
USE_EXPLOSION = True
EXPLOSION_Y = 120
EXPLOSION_OFFSET_X = -10
EXPLOSION_DEFAULT_DURATION = 100




class PartyOverlay:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Party Overlay Window")
        self.clock = pygame.time.Clock()
        self.running = True

        # State
        self.party = {}
        self.deaths = 0
        self.order_counter = 0
        
        # Resources
        self.load_resources()
        
        # Explosion Animation State
        self.frame_index = -1
        self.frame_time = 0
        self.fainted_x = 0

        # Event File
        try:
            self.event_file = open(EVENT_PATH, "r")
            # Seek to end of file to read only new events
            self.skip_existing_events()
        except FileNotFoundError:
            print(f"Error: Could not find {EVENT_PATH}. Creating a new one.")
            with open(EVENT_PATH, 'w') as f:
                pass
            self.event_file = open(EVENT_PATH, "r")

    # Loads static resources (background and sounds).
    def load_resources(self):
        # Background
        try:
            self.background = pygame.image.load(BACKGROUND_IMAGE_PATH)
            self.background = pygame.transform.scale_by(self.background, BACKGROUND_SCALE)
            self.background_alpha = 0
            self.background.set_alpha(self.background_alpha)
        except pygame.error as e:
            print(f"Failed to load background: {e}")
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)) # Fallback

        # Explosion GIF
        try:
            self.explosion_frames, self.explosion_durations = self.load_gif(EXPLOSION_GIF_PATH)
        except Exception as e:
            print(f"Failed to load explosion gif: {e}")
            self.explosion_frames = []

        # Sound
        try:
            self.explosion_sound = pygame.mixer.Sound(EXPLOSION_SOUND_PATH)
        except pygame.error as e:
            print(f"Failed to load sound: {e}")
            self.explosion_sound = None

    # Loads a GIF and extracts frames + durations.
    def load_gif(self, path):
        frames = []
        durations = []
        try:
            gif = Image.open(path)
            for frame in ImageSequence.Iterator(gif):
                frame = frame.convert("RGBA")
                duration = frame.info.get("duration", EXPLOSION_DEFAULT_DURATION)
                if duration == 0:
                    duration = EXPLOSION_DEFAULT_DURATION
                
                pygame_image = pygame.image.fromstring(
                    frame.tobytes(), frame.size, frame.mode
                ).convert_alpha() # Ensure alpha channel is handled correctly
                
                frames.append(pygame_image)
                durations.append(duration)
        except Exception as e:
             print(f"Error loading GIF {path}: {e}")
             return [], []
        
        if len(frames) == 0:
            print("ERROR: No frames loaded! Check if the file is a valid GIF.")
            raise ValueError(f"No frames loaded from {path}")

        print(f"Loaded {len(frames)} frames for explosion.")
        return frames, durations

    # Loads a pokemon sprite safely.
    def get_pokemon_sprite(self, pokemon_name):
        try:
            path = os.path.join(ICON_DIR, f"{pokemon_name.lower()}.png")
            return pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            print(f"Sprite not found for {pokemon_name}, using error icon.")
            try:
                return pygame.image.load(ERROR_ICON_PATH).convert_alpha()
            except:
                 return pygame.Surface((32, 32)) # Ultimate fallback

    # Skips existing lines in the event file to start fresh. (Saves previous sessions instead of deleting them)
    def skip_existing_events(self):        
        while self.event_file.readline():
            pass

    # Reads and creates effects from new lines in reading file.
    def process_events(self):
        line = self.event_file.readline()
        while line:
            parts = line.split()
            if not parts:
                line = self.event_file.readline()
                continue
            
            command = parts[0]
            
            if command == "JOIN" and len(parts) >= 3:
                # JOIN <id> <name>
                pid, name = parts[1], parts[2]
                
                # Reuse order if pokemon is already in party (to handle re-joins/log replay)
                if pid in self.party:
                    current_order = self.party[pid]["order"]
                else:
                    current_order = self.order_counter
                    self.order_counter += 1

                self.party[pid] = {
                    "name": name,
                    "sprite": self.get_pokemon_sprite(name),
                    "order": current_order
                }
                print(f"{name} JOINED! (Order: {current_order})")

            elif command == "EVOLVE" and len(parts) >= 3:
                # EVOLVE <id> <new_name>
                pid, new_name = parts[1], parts[2]
                if pid in self.party:
                    old_name = self.party[pid]["name"]
                    self.party[pid]["name"] = new_name
                    self.party[pid]["sprite"] = self.get_pokemon_sprite(new_name)
                    print(f"{old_name} EVOLVED INTO {new_name}!")

            elif command == "FAINT" and len(parts) >= 2:
                # FAINT <id>
                pid = parts[1]
                if pid in self.party:
                    self.party[pid]["sprite"].set_alpha(FAINTED_ALPHA) # Dim the sprite
                    self.deaths += 1
                    
                    if USE_EXPLOSION:
                        # Trigger explosion
                        self.frame_index = 0 
                        # Reset frame_time to ensure it starts from 0 for the first frame
                        self.frame_time = 0
                        # Calculate position: image_x starts at 200, + 25 per order. 
                        self.fainted_x = PARTY_START_X + (PARTY_SPACING_X * self.party[pid]["order"]) + EXPLOSION_OFFSET_X 
                        
                        if self.explosion_sound:
                            self.explosion_sound.play()
                            
                    print(f"{self.party[pid]['name']} FAINTED!")

            line = self.event_file.readline()

    # Updates animation states.
    def update(self, dt):
        # Explosion Animation
        if self.frame_index >= 0:
            self.frame_time += dt
            current_duration = self.explosion_durations[self.frame_index] if self.frame_index < len(self.explosion_durations) else EXPLOSION_DEFAULT_DURATION
            
            if self.frame_time >= current_duration:
                self.frame_time = 0
                self.frame_index += 1
                if self.frame_index >= len(self.explosion_frames):
                    self.frame_index = -1

        # Background Fade
        target_alpha = min(255, BACKGROUND_DEATH_ALPHA_MULTIPLIER * self.deaths)
        if self.background_alpha < target_alpha:
            self.background_alpha += BACKGROUND_FADE_SPEED
            self.background.set_alpha(int(self.background_alpha))

    def draw(self):
        self.screen.fill(BASE_COLOR)
        
        # Draw Background
        self.screen.blit(self.background, BACKGROUND_POS)

        # Draw Party
        base_x, base_y = PARTY_START_X, PARTY_START_Y
        # Sort by order to ensure consistent rendering if dict is unordered (though py3.7+ is ordered)
        sorted_party = sorted(self.party.values(), key=lambda x: x['order'])
        
        for i, member in enumerate(sorted_party):
            x = base_x + (i * PARTY_SPACING_X)
            self.screen.blit(member["sprite"], (x, base_y))

        # Draw Explosion
        if USE_EXPLOSION and self.frame_index >= 0 and self.frame_index < len(self.explosion_frames):
            self.screen.blit(self.explosion_frames[self.frame_index], (self.fainted_x, EXPLOSION_Y))

        pygame.display.flip()

    # Main game loop.
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
            
            self.process_events()
            self.update(dt)
            self.draw()

        self.cleanup()

    def cleanup(self):
        if self.event_file:
            self.event_file.close()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    app = PartyOverlay()
    app.run()