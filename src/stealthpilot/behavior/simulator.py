"""
Behavior simulation module - provides human-like interaction patterns.

Simulates realistic user behavior including mouse movements, keyboard input,
scrolling patterns, and page interaction sequences to evade bot detection.
"""

import asyncio
import random
import math
from typing import Optional, List, Tuple, Dict, Any
from dataclasses import dataclass


@dataclass
class MouseTrajectory:
    """Represents a mouse movement trajectory point."""
    x: float
    y: float
    timestamp: float
    pressure: float = 0.5


class BehaviorSimulator:
    """Simulates human-like browser interaction behavior.

    Provides methods for generating realistic mouse movements, typing patterns,
    scrolling behavior, and page interaction sequences that mimic human users.

    Example:
        >>> simulator = BehaviorSimulator()
        >>> trajectory = simulator.generate_mouse_path((0, 0), (500, 300))
        >>> for point in trajectory:
        ...     await page.mouse.move(point.x, point.y)
    """

    def __init__(
        self,
        typing_speed_wpm: int = 60,
        mouse_speed: int = 5,
        scroll_step: int = 100,
        click_variance_ms: Tuple[int, int] = (50, 200),
    ):
        """Initialize behavior simulator.

        Args:
            typing_speed_wpm: Words per minute for typing simulation.
            mouse_speed: Mouse movement speed (pixels per step).
            scroll_step: Scroll step size in pixels.
            click_variance_ms: Min/max variance for click timing.
        """
        self._typing_speed_wpm = typing_speed_wpm
        self._mouse_speed = mouse_speed
        self._scroll_step = scroll_step
        self._click_variance = click_variance_ms
        self._rng = random.Random()

    def generate_mouse_path(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        steps: Optional[int] = None,
    ) -> List[MouseTrajectory]:
        """Generate a realistic mouse movement path using Bezier curves.

        Creates a smooth, curved mouse path with slight random variations
        that mimics natural human mouse movement.

        Args:
            start: Starting (x, y) coordinates.
            end: Ending (x, y) coordinates.
            steps: Number of intermediate steps. Auto-calculated if None.

        Returns:
            List of MouseTrajectory points along the path.
        """
        if steps is None:
            distance = math.sqrt((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2)
            steps = max(5, int(distance / self._mouse_speed))

        # Generate control points for cubic Bezier curve
        dx = end[0] - start[0]
        dy = end[1] - start[1]

        # Add perpendicular offset for natural curve
        perp_x = -dy * 0.2 * self._rng.uniform(-1, 1)
        perp_y = dx * 0.2 * self._rng.uniform(-1, 1)

        ctrl1 = (
            start[0] + dx * 0.33 + perp_x,
            start[1] + dy * 0.33 + perp_y,
        )
        ctrl2 = (
            start[0] + dx * 0.66 - perp_x * 0.5,
            start[1] + dy * 0.66 - perp_y * 0.5,
        )

        trajectory = []
        base_time = 0.0

        for i in range(steps + 1):
            t = i / steps

            # Cubic Bezier formula
            x = (
                (1 - t) ** 3 * start[0]
                + 3 * (1 - t) ** 2 * t * ctrl1[0]
                + 3 * (1 - t) * t ** 2 * ctrl2[0]
                + t ** 3 * end[0]
            )
            y = (
                (1 - t) ** 3 * start[1]
                + 3 * (1 - t) ** 2 * t * ctrl1[1]
                + 3 * (1 - t) * t ** 2 * ctrl2[1]
                + t ** 3 * end[1]
            )

            # Add micro-jitter for realism
            if 0 < i < steps:
                x += self._rng.gauss(0, 0.5)
                y += self._rng.gauss(0, 0.5)

            # Simulate acceleration/deceleration
            speed_factor = math.sin(t * math.pi) * 0.5 + 0.5
            time_step = (1.0 / steps) * (0.5 + speed_factor)
            base_time += time_step

            # Pressure variation
            pressure = 0.3 + 0.4 * speed_factor + self._rng.uniform(-0.05, 0.05)

            trajectory.append(MouseTrajectory(
                x=x, y=y, timestamp=base_time, pressure=max(0, min(1, pressure))
            ))

        return trajectory

    def generate_typing_delay(self, char: str) -> float:
        """Generate a realistic delay for typing a single character.

        Simulates variable typing speed with longer pauses for special keys
        and occasional longer "thinking" pauses.

        Args:
            char: The character being typed.

        Returns:
            Delay in seconds before typing this character.
        """
        base_delay = 60.0 / (self._typing_speed_wpm * 5)  # seconds per character

        # Longer delay for uppercase (shift key)
        if char.isupper():
            base_delay *= 1.8

        # Longer delay for numbers and special characters
        if not char.isalpha() and not char.isspace():
            base_delay *= 1.5

        # Longer delay after space (word boundary)
        if char == " ":
            base_delay *= 1.3

        # Add random variance (±40%)
        variance = base_delay * 0.4
        delay = base_delay + self._rng.uniform(-variance, variance)

        # Occasional longer pause (simulating thinking)
        if self._rng.random() < 0.03:  # 3% chance
            delay += self._rng.uniform(0.3, 0.8)

        # Occasional quick burst (simulating fast typing)
        if self._rng.random() < 0.05:  # 5% chance
            delay *= 0.3

        return max(0.02, delay)

    def generate_scroll_sequence(
        self,
        total_distance: int,
        direction: str = "down",
    ) -> List[Tuple[int, int]]:
        """Generate a realistic scrolling sequence.

        Creates a series of scroll actions with varying step sizes and
        occasional pauses, mimicking natural reading behavior.

        Args:
            total_distance: Total distance to scroll in pixels.
            direction: Scroll direction ("up" or "down").

        Returns:
            List of (scroll_amount, pause_ms) tuples.
        """
        sequence = []
        remaining = abs(total_distance)
        multiplier = 1 if direction == "down" else -1

        while remaining > 0:
            # Variable step size (60-140% of base)
            step = int(self._scroll_step * self._rng.uniform(0.6, 1.4))
            step = min(step, remaining)

            # Pause between scrolls (reading time)
            pause = self._rng.uniform(50, 300)

            # Occasional longer pause (reading content)
            if self._rng.random() < 0.15:
                pause += self._rng.uniform(500, 2000)

            # Occasional scroll back (re-reading)
            if self._rng.random() < 0.05 and len(sequence) > 2:
                back_step = int(step * self._rng.uniform(0.3, 0.7))
                sequence.append((multiplier * -back_step, 200))

            sequence.append((multiplier * step, int(pause)))
            remaining -= step

        return sequence

    def generate_click_pattern(self) -> Dict[str, Any]:
        """Generate a realistic click behavior pattern.

        Returns:
            Dictionary with click timing and movement parameters.
        """
        return {
            "pre_click_delay_ms": self._rng.uniform(*self._click_variance),
            "click_duration_ms": self._rng.uniform(50, 150),
            "post_click_delay_ms": self._rng.uniform(100, 500),
            "movement_before_click": self._rng.random() < 0.7,  # 70% chance of mouse movement
            "double_click_chance": 0.02,  # 2% chance of accidental double-click
        }

    def generate_page_interaction_sequence(self) -> List[Dict[str, Any]]:
        """Generate a realistic page interaction sequence.

        Creates a sequence of actions that a real user would perform
        when visiting a webpage: scanning, scrolling, occasional clicks.

        Returns:
            List of action dictionaries describing the interaction sequence.
        """
        actions = []

        # Initial scan (1-3 seconds)
        actions.append({
            "type": "wait",
            "duration_ms": self._rng.uniform(1000, 3000),
        })

        # Scroll through page
        scroll_distance = self._rng.randint(500, 3000)
        scroll_seq = self.generate_scroll_sequence(scroll_distance)

        for scroll_amount, pause in scroll_seq:
            actions.append({
                "type": "scroll",
                "amount": scroll_amount,
                "pause_after_ms": pause,
            })

            # Occasional mouse movement during scroll
            if self._rng.random() < 0.3:
                actions.append({
                    "type": "mouse_move",
                    "target": (
                        self._rng.uniform(100, 800),
                        self._rng.uniform(100, 600),
                    ),
                })

        # Final pause
        actions.append({
            "type": "wait",
            "duration_ms": self._rng.uniform(500, 2000),
        })

        return actions
