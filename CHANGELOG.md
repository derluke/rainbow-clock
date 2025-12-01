# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-12-01

### Added
- Initial release
- Beautiful analog clock with rainbow gradients
- Perfect circular design with aspect ratio compensation
- Numbered hour markers (1-12) with glowing effects
- Three distinct clock hands (hour, minute, second)
- 7 dynamic particle effects:
  - Classic (no effects)
  - Fireworks (colorful bursts)
  - Rain (rainbow raindrops)
  - Stars (twinkling stars)
  - Matrix (falling characters)
  - Sparkle (orbiting sparkles)
  - Snow (falling snowflakes)
- Minute change celebration with 3-second fireworks display
- Interactive controls:
  - SPACE to cycle through effects
  - R to toggle random mode (auto-switches every 10s)
  - Ctrl+C to exit
- Smooth 20 FPS animation without flickering
- Custom particle physics system
- Glow effects on markers and clock hands
- Pulsing current hour indicator
- RGB true color support (16 million colors)

### Technical
- Bresenham's line algorithm for clock hands
- Ellipse drawing with aspect ratio compensation
- ANSI escape codes for positioning and colors
- Non-blocking input handling
- Proper terminal state management

[0.1.0]: https://github.com/derluke/rainbow-clock/releases/tag/v0.1.0
