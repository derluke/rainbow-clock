#!/usr/bin/env python3
"""
Amazing Terminal Analog Clock
Features: Rainbow gradients, glow effects, smooth animations
"""

import math
import time
import os
import sys
from datetime import datetime
from collections import defaultdict


class TerminalClock:
    def __init__(self, radius=20):
        self.radius = radius
        # Terminal characters are roughly 2x as tall as wide, so we double the width
        self.aspect_ratio = 2.0
        self.width = int(radius * 2 * self.aspect_ratio + 10)
        self.height = radius * 2 + 5
        self.center_x = self.width // 2
        self.center_y = self.height // 2
        self.last_output = ""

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
        # More points for smoother circle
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

        # Calculate angles (0 degrees = 12 o'clock, clockwise)
        second_angle = (second + millisecond / 1000) * 6 - 90
        minute_angle = (minute + second / 60) * 6 - 90
        hour_angle = (hour + minute / 60) * 30 - 90

        # Create canvas
        canvas = {}

        # Rotating hue for rainbow effect
        base_hue = (time.time() * 50) % 360

        # Draw outer circle with rainbow gradient (compensate for aspect ratio)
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

            # Marker position (outer)
            marker_dist_x = (self.radius - 2) * self.aspect_ratio
            marker_dist_y = self.radius - 2
            mx = int(self.center_x + marker_dist_x * math.cos(angle))
            my = int(self.center_y + marker_dist_y * math.sin(angle))

            # Number position (slightly further out)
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

            # Draw number
            hour_num = 12 if i == 0 else i
            num_str = str(hour_num)

            # Adjust position for double-digit numbers
            if hour_num >= 10:
                nx -= 1

            # Draw each digit
            for digit_offset, digit in enumerate(num_str):
                digit_x = nx + digit_offset
                if 0 <= digit_x < self.width and 0 <= ny < self.height:
                    canvas[(digit_x, ny)] = (digit, color)

        # Draw hour hand (short, thick) - compensate for aspect ratio
        hour_len_x = self.radius * 0.5 * self.aspect_ratio
        hour_len_y = self.radius * 0.5
        hx = int(self.center_x + hour_len_x * math.cos(math.radians(hour_angle)))
        hy = int(self.center_y + hour_len_y * math.sin(math.radians(hour_angle)))
        hour_points = self.draw_line(self.center_x, self.center_y, hx, hy)

        hour_color = (255, 100, 100)  # Red
        for i, (x, y) in enumerate(hour_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                canvas[(x, y)] = ('█', hour_color)
                if i > len(hour_points) * 0.7:  # Add glow to tip
                    self.add_glow(canvas, x, y, '█', hour_color, 1)

        # Draw minute hand (medium) - compensate for aspect ratio
        minute_len_x = self.radius * 0.7 * self.aspect_ratio
        minute_len_y = self.radius * 0.7
        mx = int(self.center_x + minute_len_x * math.cos(math.radians(minute_angle)))
        my = int(self.center_y + minute_len_y * math.sin(math.radians(minute_angle)))
        minute_points = self.draw_line(self.center_x, self.center_y, mx, my)

        minute_color = (100, 255, 100)  # Green
        for i, (x, y) in enumerate(minute_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                canvas[(x, y)] = ('▓', minute_color)
                if i > len(minute_points) * 0.8:
                    self.add_glow(canvas, x, y, '▓', minute_color, 1)

        # Draw second hand (long, thin, with trail) - compensate for aspect ratio
        second_len_x = self.radius * 0.85 * self.aspect_ratio
        second_len_y = self.radius * 0.85
        sx = int(self.center_x + second_len_x * math.cos(math.radians(second_angle)))
        sy = int(self.center_y + second_len_y * math.sin(math.radians(second_angle)))
        second_points = self.draw_line(self.center_x, self.center_y, sx, sy)

        second_color = (100, 200, 255)  # Cyan
        for i, (x, y) in enumerate(second_points):
            if 0 <= x < self.width and 0 <= y < self.height:
                progress = i / len(second_points)
                if progress > 0.9:
                    canvas[(x, y)] = ('◈', second_color)
                    self.add_glow(canvas, x, y, '◈', second_color, 2)
                else:
                    canvas[(x, y)] = ('│', second_color)

        # Draw center dot with rainbow pulse
        center_hue = (base_hue + 180) % 360
        center_color = self.get_rainbow_color(center_hue)
        canvas[(self.center_x, self.center_y)] = ('◉', center_color)
        self.add_glow(canvas, self.center_x, self.center_y, '◉', center_color, 2)

        # Render to string
        output = []

        # Title with gradient
        title = "═══════════ RAINBOW ANALOG CLOCK ═══════════"
        title_line = ""
        for i, char in enumerate(title):
            color = self.get_gradient_color(i, len(title), base_hue)
            title_line += self.rgb_to_ansi(*color) + char
        output.append(title_line + "\033[0m")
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
            output.append(line + "\033[0m\033[K")  # Clear to end of line to prevent artifacts

        # Digital time display with effects
        time_str = now.strftime("%H:%M:%S")
        digital_line = ""
        for i, char in enumerate(time_str):
            color = self.get_gradient_color(i, len(time_str), base_hue + 180)
            digital_line += self.rgb_to_ansi(*color) + "█" if char != ":" else self.rgb_to_ansi(*color) + ":"
            if char.isdigit():
                digital_line += char

        output.append("")
        output.append(f"              ╔═══════════════╗")
        output.append(f"              ║   {time_str}   ║")
        output.append(f"              ╚═══════════════╝")
        output.append("")
        output.append("\033[90m              Press Ctrl+C to exit\033[0m")
        output.append("\033[K")  # Clear any remaining artifacts below

        return "\n".join(output)

    def run(self):
        print("\033[?1049h")  # Switch to alternate buffer
        print("\033[2J")      # Clear screen
        print("\033[?25l")    # Hide cursor
        sys.stdout.flush()

        try:
            while True:
                output = self.render()
                # Move cursor to home position and overwrite
                sys.stdout.write("\033[H" + output)
                sys.stdout.flush()
                time.sleep(0.05)  # 20 FPS for smooth animation
        except KeyboardInterrupt:
            pass
        finally:
            print("\033[?1049l")  # Switch back to normal buffer
            print("\033[?25h")  # Show cursor
            print("\n\033[92m✓ Clock stopped. Have a great day!\033[0m\n")


if __name__ == "__main__":
    clock = TerminalClock(radius=18)
    clock.run()
