#!/usr/bin/env python3
"""
Amazing Terminal Analog Clock with Dynamic Effects
Features: Rainbow gradients, glow effects, smooth animations, and dynamic visual effects
Press SPACE to cycle through effects, 'r' for random mode
"""

__version__ = "0.1.0"
__author__ = "Lukas"
__license__ = "MIT"

import math
import time
import os
import sys
import random
import select
import termios
import tty
from datetime import datetime


class Particle:
    def __init__(self, x, y, vx, vy, color, char, lifetime):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.char = char
        self.lifetime = lifetime
        self.age = 0

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        return self.age < self.lifetime


class TerminalClock:
    def __init__(self, radius=20):
        self.radius = radius
        # Terminal characters are roughly 2x as tall as wide, so we double the width
        self.aspect_ratio = 2.0
        self.width = int(radius * 2 * self.aspect_ratio + 10)
        self.height = radius * 2 + 5
        self.center_x = self.width // 2
        self.center_y = self.height // 2

        # Effect system
        self.current_effect_index = 0
        self.random_mode = False
        self.effect_change_time = time.time()
        self.effect_duration = 10  # seconds before auto-change in random mode

        # Available effects
        self.effects = [
            "classic",
            "fireworks",
            "rain",
            "stars",
            "matrix",
            "sparkle",
            "snow",
        ]
        self.effect_names = [
            "Classic",
            "Fireworks",
            "Rain",
            "Stars",
            "Matrix",
            "Sparkle",
            "Snow",
        ]

        # Particle system
        self.particles = []
        self.last_particle_spawn = time.time()

        # Minute change detection
        self.last_minute = -1
        self.minute_celebration_active = False
        self.minute_celebration_start = 0

    def get_rainbow_color(self, hue):
        """Generate RGB color from hue (0-360)"""
        hue = hue % 360
        h = hue / 60
        x = 1 - abs(h % 2 - 1)

        if h < 1:
            r, g, b = 1, x, 0
        elif h < 2:
            r, g, b = x, 1, 0
        elif h < 3:
            r, g, b = 0, 1, x
        elif h < 4:
            r, g, b = 0, x, 1
        elif h < 5:
            r, g, b = x, 0, 1
        else:
            r, g, b = 1, 0, x

        return int(r * 255), int(g * 255), int(b * 255)

    def rgb_to_ansi(self, r, g, b):
        """Convert RGB to ANSI 256 color code"""
        return f"\033[38;2;{r};{g};{b}m"

    def get_gradient_color(self, position, max_position, hue_start=0):
        """Get color for gradient effect"""
        hue = (hue_start + (position / max_position) * 360) % 360
        return self.get_rainbow_color(hue)

    def cycle_effect(self):
        """Cycle to next effect"""
        self.current_effect_index = (self.current_effect_index + 1) % len(self.effects)
        self.particles = []  # Clear particles when changing effects
        self.effect_change_time = time.time()

    def get_input(self):
        """Non-blocking input check"""
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.read(1)
        return None

    def trigger_minute_celebration(self):
        """Trigger a special celebration effect when the minute changes"""
        self.minute_celebration_active = True
        self.minute_celebration_start = time.time()

        # Create a burst of fireworks from multiple points around the clock
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            cx = self.center_x + int(self.radius * self.aspect_ratio * 0.7 * math.cos(rad))
            cy = self.center_y + int(self.radius * 0.7 * math.sin(rad))
            color = self.get_rainbow_color(angle)

            # Create burst from this point
            for _ in range(12):
                burst_angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(5, 12)
                self.particles.append(Particle(
                    cx, cy,
                    math.cos(burst_angle) * speed,
                    math.sin(burst_angle) * speed,
                    color, random.choice(['*', '✦', '✧', '◆', '●']), 1.5
                ))

        # Add some sparkles around the entire clock
        for _ in range(30):
            angle = random.uniform(0, 2 * math.pi)
            dist = random.uniform(self.radius * 0.3, self.radius * 1.1) * self.aspect_ratio
            x = self.center_x + math.cos(angle) * dist
            y = self.center_y + math.sin(angle) * dist / self.aspect_ratio
            color = self.get_rainbow_color(random.randint(0, 360))
            self.particles.append(Particle(
                x, y,
                random.uniform(-3, 3),
                random.uniform(-2, 2),
                color, random.choice(['✦', '✧', '★', '*']), 2.0
            ))

    def update_particles(self, dt):
        """Update particle system based on current effect"""
        effect_name = self.effects[self.current_effect_index]

        # Update existing particles
        self.particles = [p for p in self.particles if p.update(dt)]

        # Check if celebration is over
        if self.minute_celebration_active:
            if time.time() - self.minute_celebration_start > 3.0:  # 3 second celebration
                self.minute_celebration_active = False
            else:
                # During celebration, don't spawn regular particles
                return

        # Spawn new particles based on effect
        current_time = time.time()
        spawn_rate = 0.05  # seconds between spawns

        if current_time - self.last_particle_spawn < spawn_rate:
            return

        self.last_particle_spawn = current_time

        if effect_name == "fireworks":
            # Occasional firework bursts
            if random.random() < 0.3:
                cx = random.randint(5, self.width - 5)
                cy = random.randint(5, self.height - 5)
                color = self.get_rainbow_color(random.randint(0, 360))
                for _ in range(15):
                    angle = random.uniform(0, 2 * math.pi)
                    speed = random.uniform(2, 8)
                    self.particles.append(Particle(
                        cx, cy,
                        math.cos(angle) * speed,
                        math.sin(angle) * speed,
                        color, '*', 1.0
                    ))

        elif effect_name == "rain":
            # Continuous rain drops
            for _ in range(2):
                x = random.randint(0, self.width)
                color = self.get_rainbow_color(random.randint(180, 240))  # Blue-ish
                self.particles.append(Particle(
                    x, 0, 0, 15, color, '|', 2.0
                ))

        elif effect_name == "stars":
            # Twinkling stars
            for _ in range(3):
                x = random.randint(0, self.width)
                y = random.randint(0, self.height)
                color = (255, 255, random.randint(150, 255))
                # Use only single-width characters to avoid layout issues
                chars = ['·', '✦', '✧', '★', '*', '•']
                self.particles.append(Particle(
                    x, y, 0, 0, color, random.choice(chars), random.uniform(0.5, 2.0)
                ))

        elif effect_name == "matrix":
            # Matrix falling characters
            for _ in range(3):
                x = random.randint(0, self.width)
                color = (0, random.randint(150, 255), 0)  # Green
                char = chr(random.randint(33, 126))
                self.particles.append(Particle(
                    x, 0, 0, 10, color, char, 3.0
                ))

        elif effect_name == "sparkle":
            # Sparkles around the clock
            for _ in range(5):
                angle = random.uniform(0, 2 * math.pi)
                dist = random.uniform(self.radius * 0.8, self.radius * 1.2) * self.aspect_ratio
                x = self.center_x + math.cos(angle) * dist
                y = self.center_y + math.sin(angle) * dist / self.aspect_ratio
                color = self.get_rainbow_color(random.randint(0, 360))
                self.particles.append(Particle(
                    x, y, random.uniform(-2, 2), random.uniform(-1, 1),
                    color, random.choice(['✦', '✧', '◆', '◇', '*']), 0.5
                ))

        elif effect_name == "snow":
            # Gentle falling snow
            for _ in range(2):
                x = random.randint(0, self.width)
                color = (255, 255, 255)
                self.particles.append(Particle(
                    x, 0, random.uniform(-1, 1), random.uniform(3, 6),
                    color, random.choice(['*', '❅', '·', '•', '❆']), 5.0
                ))

    def draw_line(self, x0, y0, x1, y1):
        """Bresenham's line algorithm"""
        points = []
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy

        while True:
            points.append((x0, y0))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

        return points

    def draw_ellipse(self, cx, cy, rx, ry):
        """Draw ellipse to compensate for terminal aspect ratio"""
        points = []
        for angle in range(0, 360, 2):
            rad = math.radians(angle)
            x = int(cx + rx * math.cos(rad))
            y = int(cy + ry * math.sin(rad))
            points.append((x, y))
        return points

    def add_glow(self, canvas, x, y, char, color, intensity=2):
        """Add glow effect around a point"""
        for dx in range(-intensity, intensity + 1):
            for dy in range(-intensity, intensity + 1):
                dist = math.sqrt(dx*dx + dy*dy)
                if dist <= intensity:
                    gx, gy = x + dx, y + dy
                    if 0 <= gx < self.width and 0 <= gy < self.height:
                        glow_factor = 1 - (dist / intensity)
                        if glow_factor > 0.3:
                            r, g, b = color
                            glow_r = int(r * glow_factor * 0.5)
                            glow_g = int(g * glow_factor * 0.5)
                            glow_b = int(b * glow_factor * 0.5)
                            if (gx, gy) not in canvas or canvas[(gx, gy)][0] in [' ', '·', '░']:
                                canvas[(gx, gy)] = ('░' if glow_factor > 0.6 else '·',
                                                   (glow_r, glow_g, glow_b))

    def render(self):
        now = datetime.now()
        hour = now.hour % 12
        minute = now.minute
        second = now.second
        millisecond = now.microsecond // 1000

        # Detect minute change and trigger celebration
        if minute != self.last_minute:
            if self.last_minute != -1:  # Don't trigger on first render
                self.trigger_minute_celebration()
            self.last_minute = minute

        # Calculate angles (0 degrees = 12 o'clock, clockwise)
        second_angle = (second + millisecond / 1000) * 6 - 90
        minute_angle = (minute + second / 60) * 6 - 90
        hour_angle = (hour + minute / 60) * 30 - 90

        # Update particles
        self.update_particles(0.05)

        # Create canvas
        canvas = {}

        # Draw particles first (background layer)
        for particle in self.particles:
            px, py = int(particle.x), int(particle.y)
            if 0 <= px < self.width and 0 <= py < self.height:
                # Fade out based on age
                fade = 1.0 - (particle.age / particle.lifetime)
                r, g, b = particle.color
                faded_color = (int(r * fade), int(g * fade), int(b * fade))
                canvas[(px, py)] = (particle.char, faded_color)

        # Rotating hue for rainbow effect
        base_hue = (time.time() * 50) % 360

        # Draw outer circle with rainbow gradient
        rx = int(self.radius * self.aspect_ratio)
        ry = self.radius
        outer_points = self.draw_ellipse(self.center_x, self.center_y, rx, ry)
        for i, (x, y) in enumerate(outer_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                color = self.get_gradient_color(i, len(outer_points), base_hue)
                canvas[(x, y)] = ('●', color)

        # Draw hour markers with numbers
        for i in range(12):
            angle = math.radians(i * 30 - 90)

            # Marker position
            marker_dist_x = (self.radius - 2) * self.aspect_ratio
            marker_dist_y = self.radius - 2
            mx = int(self.center_x + marker_dist_x * math.cos(angle))
            my = int(self.center_y + marker_dist_y * math.sin(angle))

            # Number position
            num_dist_x = (self.radius - 5) * self.aspect_ratio
            num_dist_y = self.radius - 5
            nx = int(self.center_x + num_dist_x * math.cos(angle))
            ny = int(self.center_y + num_dist_y * math.sin(angle))

            hue = (base_hue + i * 30) % 360
            color = self.get_rainbow_color(hue)

            # Draw marker
            if 0 <= mx < self.width and 0 <= my < self.height:
                if i % 3 == 0:
                    marker = '◆'
                    self.add_glow(canvas, mx, my, marker, color, 2)
                else:
                    marker = '◇'
                canvas[(mx, my)] = (marker, color)

            # Draw number with pulse effect
            hour_num = 12 if i == 0 else i
            num_str = str(hour_num)

            if hour_num == (now.hour % 12 if now.hour % 12 != 0 else 12):
                pulse = abs(math.sin(time.time() * 3))
                r, g, b = color
                color = (int(r * (0.5 + pulse * 0.5)),
                        int(g * (0.5 + pulse * 0.5)),
                        int(b * (0.5 + pulse * 0.5)))

            if hour_num >= 10:
                nx -= 1

            for digit_offset, digit in enumerate(num_str):
                digit_x = nx + digit_offset
                if 0 <= digit_x < self.width and 0 <= ny < self.height:
                    canvas[(digit_x, ny)] = (digit, color)

        # Draw hour hand
        hour_len_x = self.radius * 0.5 * self.aspect_ratio
        hour_len_y = self.radius * 0.5
        hx = int(self.center_x + hour_len_x * math.cos(math.radians(hour_angle)))
        hy = int(self.center_y + hour_len_y * math.sin(math.radians(hour_angle)))
        hour_points = self.draw_line(self.center_x, self.center_y, hx, hy)

        hour_color = (255, 100, 100)
        for i, (x, y) in enumerate(hour_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                canvas[(x, y)] = ('█', hour_color)
                if i > len(hour_points) * 0.7:
                    self.add_glow(canvas, x, y, '█', hour_color, 1)

        # Draw minute hand
        minute_len_x = self.radius * 0.7 * self.aspect_ratio
        minute_len_y = self.radius * 0.7
        mx = int(self.center_x + minute_len_x * math.cos(math.radians(minute_angle)))
        my = int(self.center_y + minute_len_y * math.sin(math.radians(minute_angle)))
        minute_points = self.draw_line(self.center_x, self.center_y, mx, my)

        minute_color = (100, 255, 100)
        for i, (x, y) in enumerate(minute_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                canvas[(x, y)] = ('▓', minute_color)
                if i > len(minute_points) * 0.8:
                    self.add_glow(canvas, x, y, '▓', minute_color, 1)

        # Draw second hand
        second_len_x = self.radius * 0.85 * self.aspect_ratio
        second_len_y = self.radius * 0.85
        sx = int(self.center_x + second_len_x * math.cos(math.radians(second_angle)))
        sy = int(self.center_y + second_len_y * math.sin(math.radians(second_angle)))
        second_points = self.draw_line(self.center_x, self.center_y, sx, sy)

        second_color = (100, 200, 255)
        for i, (x, y) in enumerate(second_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                progress = i / len(second_points)
                if progress > 0.9:
                    canvas[(x, y)] = ('◈', second_color)
                    self.add_glow(canvas, x, y, '◈', second_color, 2)
                else:
                    canvas[(x, y)] = ('│', second_color)

        # Draw center dot
        center_hue = (base_hue + 180) % 360
        center_color = self.get_rainbow_color(center_hue)
        canvas[(self.center_x, self.center_y)] = ('◉', center_color)
        self.add_glow(canvas, self.center_x, self.center_y, '◉', center_color, 2)

        # Render to string
        output = []

        # Animated title - centered
        title = "═══════════ RAINBOW ANALOG CLOCK ═══════════"
        wave_offset = (time.time() * 5) % (2 * math.pi)
        title_line = ""
        for i, char in enumerate(title):
            wave = math.sin(wave_offset + i * 0.3) * 30
            hue = (base_hue + i * 8 + wave) % 360
            color = self.get_rainbow_color(hue)
            title_line += self.rgb_to_ansi(*color) + char

        # Center the title based on clock width
        title_padding = (self.width - len(title)) // 2
        output.append(" " * title_padding + title_line + "\033[0m")
        output.append("")

        # Draw canvas
        for y in range(self.height):
            line = ""
            for x in range(self.width):
                if (x, y) in canvas:
                    char, color = canvas[(x, y)]
                    line += self.rgb_to_ansi(*color) + char
                else:
                    line += " "
            output.append(line + "\033[0m\033[K")

        output.append("")

        # Digital time display and effect status on same line
        time_str = now.strftime("%H:%M:%S")
        shimmer_offset = (time.time() * 10) % len(time_str)
        shimmer_chars = "═━═"
        shimmer_idx = int(time.time() * 10) % len(shimmer_chars)
        border_char = shimmer_chars[shimmer_idx]

        # Top border
        output.append(f"    ╔{border_char * 15}╗")

        # Time display line with effect status
        time_line = "    ║   "
        for i, char in enumerate(time_str):
            dist_from_shimmer = abs(i - shimmer_offset)
            brightness = max(0.6, 1 - dist_from_shimmer * 0.1)
            color = self.get_gradient_color(i, len(time_str), base_hue + 180)
            r, g, b = color
            time_line += self.rgb_to_ansi(int(r * brightness), int(g * brightness), int(b * brightness)) + char
        time_line += "\033[0m    ║"

        # Add effect info on same line
        effect_name = self.effect_names[self.current_effect_index]
        mode_text = " [RANDOM]" if self.random_mode else ""
        celebration_text = " 🎉" if self.minute_celebration_active else ""
        status_color = self.rgb_to_ansi(*self.get_rainbow_color(base_hue))
        time_line += f"    {status_color}▶ Effect: {effect_name}{mode_text}{celebration_text}\033[0m"

        output.append(time_line + "\033[K")

        # Bottom border
        output.append(f"    ╚{border_char * 15}╝")
        output.append("")

        # Controls
        output.append("\033[90m    [SPACE] Cycle Effect  [R] Random Mode  [Ctrl+C] Exit\033[0m\033[K")
        output.append("\033[K")

        return "\n".join(output)

    def run(self):
        # Save terminal settings
        old_settings = termios.tcgetattr(sys.stdin)

        try:
            # Setup terminal for non-blocking input
            tty.setcbreak(sys.stdin.fileno())

            print("\033[?1049h")  # Switch to alternate buffer
            print("\033[2J")      # Clear screen
            print("\033[?25l")    # Hide cursor
            sys.stdout.flush()

            while True:
                # Check for random mode auto-change
                if self.random_mode and (time.time() - self.effect_change_time) > self.effect_duration:
                    self.current_effect_index = random.randint(0, len(self.effects) - 1)
                    self.particles = []
                    self.effect_change_time = time.time()

                # Check for user input
                key = self.get_input()
                if key:
                    if key == ' ':  # Space to cycle
                        self.cycle_effect()
                    elif key.lower() == 'r':  # R for random mode
                        self.random_mode = not self.random_mode
                        self.effect_change_time = time.time()
                    elif key == '\x03':  # Ctrl+C
                        break

                # Render frame
                output = self.render()
                sys.stdout.write("\033[H" + output)
                sys.stdout.flush()
                time.sleep(0.05)  # 20 FPS for smooth animation

        except KeyboardInterrupt:
            pass
        finally:
            # Restore terminal settings
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

            print("\033[?1049l")  # Switch back to normal buffer
            print("\033[?25h")  # Show cursor
            print("\n\033[92m✓ Clock stopped. Have a great day!\033[0m\n")


def main():
    """Entry point for the rainbow-clock command."""
    clock = TerminalClock(radius=18)
    clock.run()


if __name__ == "__main__":
    main()
