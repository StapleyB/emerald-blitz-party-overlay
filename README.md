# Emerald Blitz Overlay

A Python-based overlay for Pokemon Emerald Blitz that tracks party data and deaths in real-time. Designed to work alongside a Lua script running in an emulator.

THIS WILL ONLY WORK WITH EMERALD BLITZ. IT WILL NOT WORK WITH VANILLA EMERALD.

## Features
- **Real-time Party Tracking**: Updates as you catch or evolve Pokemon.
- **Death Tracking**: Visualizes Pokemon fainting with an explosion animation and sound.
- **Dynamic Background**: Ominous background image fades in as deaths accumulate.

## Prerequisites
- **Python 3.x**
- **MGBA** (or any emulator that supports Lua scripting)

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup Emulator Script**:
   - Open the party_data.lua file. The first line will read `EVENT_PATH = ""`. Inside the quotes, put the path to the events.txt file included in the repository.

3. **Start the Overlay**:
   ```bash
   python party_data_overlay.py
   ```

4. **Run the Emulator Script**:
   - Open your Emulator (mGBA known to work) and start the game.
   - Navigate past the title screen to the starting room before running the script, otherwise garbage data could be interpreted as party members.
   - Load the `party_data.lua` script. This script will write game events to `events.txt`.
        - In mGBA, you can load scripts by navigating to Tools > Scripting and then in the new window navigating to File > Load Script.
   - As the script can only track party members and not the box, make sure to briefly move any box members you want tracked to the party to add them to the overlay.

5. **Capture the Overlay**:
   - Use your screen recorder to capture the overlay window.
   - The party data only takes up a small portion of the window, so crop the recording to remove the rest of the screen.
   - The overlay window will be displayed as a horizontal line in roughtly the top-left corner of the overlay window.

## Customization
- The background image that fades in as deaths accumulate can be modified by replacing the `background.png` file.
- Resize the background image to fit with the party by modifying `BACKGROUND_SCALE` in the `party_data_overlay.py` file.
- Disable the explosion animation by setting `USE_EXPLOSION` to `False` in the `party_data_overlay.py` file.
- Change the base color of the overlay by modifying `BASE_COLOR` in the `party_data_overlay.py` file (For chroma keying).
- Change how much the background fades in by modifying `BACKGROUND_ALPHA_MULTIPLIER` in the `party_data_overlay.py` file. (Default is 32, which is roughly 1/8 of the max alpha value of 255. This means the background will fully fade in after 8 deaths.) This behavior can be disabled by setting the multiplier to 0.


## Project Structure
- `party_data_overlay.py`: Main application script.
- `party_data.lua`: Lua script for the emulator.
- `MiniIcons/`: Directory containing Pokemon icons.
- `background.png`: Overlay background image that fades in as deaths accumulate.

## Known Issues
- Occasionally mons will temporarily change species when menuing. Such instances are temporary and quickly resolve themselves.
- There are probably some Pokemon with missing sprites, which will display an error icon instead. Newer mons or mons with alternate forms are more likely to be missing sprites. Please let me know on discord if you find any missing sprites!

## Credits
Created by StapleyB
