# Art-Net LED Panel Visualizer

A software preview tool for a 64×64 LED matrix panel. Listens for Art-Net UDP packets from a lighting controller and renders the output in a window, letting you see what the panel will display without needing the physical hardware connected.

## What it does

- Listens on UDP port 6454 (the standard Art-Net port)
- Receives DMX data across multiple universes (a 64×64 panel requires ~24 universes since each universe holds 512 channels / 170 RGB pixels)
- Concatenates universes in order and maps them to a 64×64 pixel grid
- Renders each LED as a small square with a gap, simulating the look of a real LED matrix

## Usage

Works with any Art-Net source: TouchDesigner, MadMapper, xLights, or similar.

```bash
python visualizer.py
```

Point your lighting software at this machine's IP on port 6454, starting at universe 0.

### Keyboard shortcuts

| Key | Action |
|-----|--------|
| `Esc` | Quit |
| `c` | Clear the LED buffer |
| `d` | Print debug info (universe list, channel counts, raw values) |

## Configuration

Edit the constants at the top of `visualizer.py`:

| Variable | Default | Description |
|----------|---------|-------------|
| `PANEL_WIDTH` | `64` | Panel width in pixels |
| `PANEL_HEIGHT` | `64` | Panel height in pixels |
| `PIXEL_SIZE` | `8` | Screen pixels per LED |
| `UNIVERSE_START` | `0` | First DMX universe |

## Dependencies

- Python 3
- `pygame`
- `numpy`

Install with:

```bash
pip install pygame numpy
```
