# 🌈 Rainbow Analog Clock

An amazing terminal-based analog clock with dynamic visual effects, rainbow gradients, and smooth animations.

## Features

✨ **Beautiful Analog Clock**
- Perfect circular design with aspect ratio compensation
- Rainbow gradient border with continuous color rotation
- Numbered hour markers (1-12) with special markers at 3, 6, 9, 12
- Three distinct hands: hour (red), minute (green), second (cyan)
- Glowing effects on hands and markers
- Pulsing current hour indicator

🎆 **7 Dynamic Visual Effects**
1. **Classic** - Clean clock without particle effects
2. **Fireworks** - Random colorful firework bursts
3. **Rain** - Continuous rainbow raindrops
4. **Stars** - Twinkling stars across the screen
5. **Matrix** - Matrix-style falling characters
6. **Sparkle** - Sparkles orbiting the clock face
7. **Snow** - Gentle falling snowflakes

🎮 **Interactive Controls**
- **SPACE** - Cycle through effects
- **R** - Toggle random mode (auto-switches every 10 seconds)
- **Ctrl+C** - Exit gracefully

⚡ **Performance**
- Smooth 20 FPS animation
- No flickering with proper double-buffering
- Efficient particle system with automatic cleanup

## Requirements

- Python 3.10+
- A terminal with true color (RGB) support
- Unix-like system (Linux, macOS)

## Installation & Usage

### Using Python directly:
```bash
python3 analog_clock.py
```

### Or the effects version:
```bash
python3 clock_tte.py
```

### Using uv:
```bash
uv run clock_tte.py
```

## Files

- `analog_clock.py` - Basic clock with rainbow effects
- `clock_tte.py` - Enhanced version with particle effects
- `pyproject.toml` - Project configuration for uv

## How It Works

The clock uses:
- **Bresenham's line algorithm** for smooth clock hands
- **Midpoint circle/ellipse algorithm** for the clock face
- **Custom particle system** with physics simulation
- **ANSI escape codes** for RGB colors and cursor positioning
- **Aspect ratio compensation** for perfect circles in terminal
- **Non-blocking input** for interactive controls

Enjoy your colorful time! ⏰✨
