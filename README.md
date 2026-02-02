# Emerald Blitz Overlay

A Python-based overlay for Pokemon Emerald that tracks party data and deaths in real-time. Designed to work alongside a Lua script running in an emulator.

## Features
- **Real-time Party Tracking**: Updates as you catch or evolve Pokemon.
- **Death Tracking**: Visualizes Pokemon fainting with an explosion animation and count.
- **Dynamic Background**: Background fades in as deaths accumulate.

## Prerequisites
- **Python 3.x**
- **MGBA** (or any emulator that supports Lua scripting)

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Emulator**:
   - Open your emulator.
   - Load the `party_data.lua` script. This script will write game events to `events.txt`.

3. **Run the Overlay**:
   ```bash
   python party_data_overlay.py
   ```

## Project Structure
- `party_data_overlay.py`: Main application script.
- `party_data.lua`: Lua script for the emulator.
- `MiniIcons/`: Directory containing Pokemon icons.
- `background.png`: Overlay background image.

## Credits
Created by StapleyB
