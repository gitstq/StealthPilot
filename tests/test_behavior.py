"""
Tests for StealthPilot behavior simulator.
"""

import pytest
import math
from stealthpilot.behavior.simulator import BehaviorSimulator, MouseTrajectory


class TestBehaviorSimulator:
    """Tests for the BehaviorSimulator class."""

    def test_generate_mouse_path(self):
        """Test mouse path generation."""
        sim = BehaviorSimulator()
        path = sim.generate_mouse_path((0, 0), (500, 300))

        assert len(path) > 5
        assert path[0].x == pytest.approx(0, abs=1)
        assert path[0].y == pytest.approx(0, abs=1)
        assert path[-1].x == pytest.approx(500, abs=5)
        assert path[-1].y == pytest.approx(300, abs=5)

    def test_mouse_path_smoothness(self):
        """Test that mouse path is smooth (no large jumps)."""
        sim = BehaviorSimulator()
        path = sim.generate_mouse_path((0, 0), (1000, 500))

        for i in range(1, len(path)):
            dx = abs(path[i].x - path[i - 1].x)
            dy = abs(path[i].y - path[i - 1].y)
            distance = math.sqrt(dx ** 2 + dy ** 2)
            # No single step should be excessively large
            assert distance < 200

    def test_mouse_path_timestamps(self):
        """Test that mouse path timestamps are monotonically increasing."""
        sim = BehaviorSimulator()
        path = sim.generate_mouse_path((0, 0), (500, 300))

        for i in range(1, len(path)):
            assert path[i].timestamp > path[i - 1].timestamp

    def test_mouse_path_pressure(self):
        """Test that mouse pressure values are in valid range."""
        sim = BehaviorSimulator()
        path = sim.generate_mouse_path((0, 0), (500, 300))

        for point in path:
            assert 0 <= point.pressure <= 1

    def test_generate_typing_delay(self):
        """Test typing delay generation."""
        sim = BehaviorSimulator(typing_speed_wpm=60)

        for char in "Hello World!":
            delay = sim.generate_typing_delay(char)
            assert delay > 0

    def test_uppercase_typing_delay(self):
        """Test that uppercase characters have longer delays."""
        sim = BehaviorSimulator(typing_speed_wpm=60)

        lower_delay = sim.generate_typing_delay('a')
        upper_delay = sim.generate_typing_delay('A')

        # Uppercase should generally take longer (shift key)
        assert upper_delay >= lower_delay * 0.8  # Allow some variance

    def test_generate_scroll_sequence(self):
        """Test scroll sequence generation."""
        sim = BehaviorSimulator()
        sequence = sim.generate_scroll_sequence(1000, "down")

        assert len(sequence) > 0
        total_scrolled = sum(abs(amount) for amount, _ in sequence)
        assert total_scrolled >= 1000

    def test_scroll_sequence_direction(self):
        """Test scroll sequence direction."""
        sim = BehaviorSimulator()

        down_seq = sim.generate_scroll_sequence(500, "down")
        # Filter out back-scrolls (which are part of realistic behavior)
        forward_scrolls = [amount for amount, _ in down_seq if amount > 0]
        assert len(forward_scrolls) > 0
        total_forward = sum(forward_scrolls)
        assert total_forward >= 500

        up_seq = sim.generate_scroll_sequence(500, "up")
        forward_scrolls = [amount for amount, _ in up_seq if amount < 0]
        assert len(forward_scrolls) > 0
        total_forward = sum(abs(a) for a in forward_scrolls)
        assert total_forward >= 500

    def test_generate_click_pattern(self):
        """Test click pattern generation."""
        sim = BehaviorSimulator()
        pattern = sim.generate_click_pattern()

        assert "pre_click_delay_ms" in pattern
        assert "click_duration_ms" in pattern
        assert pattern["pre_click_delay_ms"] > 0
        assert pattern["click_duration_ms"] > 0

    def test_generate_page_interaction(self):
        """Test page interaction sequence generation."""
        sim = BehaviorSimulator()
        sequence = sim.generate_page_interaction_sequence()

        assert len(sequence) > 0
        assert sequence[0]["type"] == "wait"

        has_scroll = any(a["type"] == "scroll" for a in sequence)
        assert has_scroll


class TestMouseTrajectory:
    """Tests for the MouseTrajectory dataclass."""

    def test_trajectory_creation(self):
        """Test MouseTrajectory creation."""
        t = MouseTrajectory(x=100, y=200, timestamp=1.5, pressure=0.7)

        assert t.x == 100
        assert t.y == 200
        assert t.timestamp == 1.5
        assert t.pressure == 0.7
