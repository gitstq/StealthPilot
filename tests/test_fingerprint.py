"""
Tests for StealthPilot fingerprint generator.
"""

import pytest
from stealthpilot.fingerprint.models import BrowserType, BrowserFingerprint, StealthConfig
from stealthpilot.fingerprint.generator import FingerprintGenerator


class TestFingerprintGenerator:
    """Tests for the FingerprintGenerator class."""

    def test_generate_chromium_fingerprint(self):
        """Test that Chromium fingerprint generation produces valid results."""
        generator = FingerprintGenerator(seed=42)
        fp = generator.generate(BrowserType.CHROMIUM)

        assert fp.user_agent != ""
        assert "Chrome" in fp.user_agent
        assert fp.platform in ("Win32", "MacIntel", "Linux x86_64")
        assert fp.viewport_width > 0
        assert fp.viewport_height > 0
        assert fp.screen_width > 0
        assert fp.screen_height > 0
        assert fp.device_pixel_ratio > 0
        assert fp.hardware_concurrency > 0
        assert fp.device_memory > 0
        assert fp.timezone != ""
        assert fp.webgl_vendor != ""
        assert fp.webgl_renderer != ""
        assert len(fp.font_list) > 0
        assert fp.canvas_hash != ""
        assert fp.audio_hash != ""

    def test_generate_firefox_fingerprint(self):
        """Test that Firefox fingerprint generation produces valid results."""
        generator = FingerprintGenerator(seed=42)
        fp = generator.generate(BrowserType.FIREFOX)

        assert fp.user_agent != ""
        assert "Firefox" in fp.user_agent
        assert fp.vendor == ""  # Firefox doesn't expose vendor

    def test_generate_webkit_fingerprint(self):
        """Test that WebKit fingerprint generation produces valid results."""
        generator = FingerprintGenerator(seed=42)
        fp = generator.generate(BrowserType.WEBKIT)

        assert fp.user_agent != ""
        assert "Safari" in fp.user_agent
        assert fp.vendor == "Apple Computer, Inc."

    def test_generate_random_browser(self):
        """Test random browser type selection."""
        generator = FingerprintGenerator(seed=42)
        fp = generator.generate()

        assert fp.user_agent != ""
        assert fp.platform != ""
        assert fp.get_fingerprint_id() != ""

    def test_generate_batch_unique(self):
        """Test that batch generation produces unique fingerprints."""
        generator = FingerprintGenerator(seed=42)
        batch = generator.generate_batch(10)

        assert len(batch) == 10
        ids = [fp.get_fingerprint_id() for fp in batch]
        assert len(set(ids)) == 10  # All unique

    def test_fingerprint_consistency(self):
        """Test that fingerprint properties are internally consistent."""
        generator = FingerprintGenerator(seed=42)

        for _ in range(20):
            fp = generator.generate()

            # Windows should have Windows UA
            if fp.platform == "Win32":
                assert "Windows" in fp.user_agent
                assert fp.max_touch_points == 0

            # macOS should have Mac UA
            if fp.platform == "MacIntel":
                assert "Macintosh" in fp.user_agent or "Mac OS X" in fp.user_agent

            # Linux should have Linux UA
            if fp.platform == "Linux x86_64":
                assert "Linux" in fp.user_agent

            # Screen should be >= viewport
            assert fp.screen_width >= fp.viewport_width
            assert fp.screen_height >= fp.viewport_height

    def test_seed_reproducibility(self):
        """Test that same seed produces same fingerprint."""
        gen1 = FingerprintGenerator(seed=123)
        gen2 = FingerprintGenerator(seed=123)

        fp1 = gen1.generate()
        fp2 = gen2.generate()

        assert fp1.get_fingerprint_id() == fp2.get_fingerprint_id()
        assert fp1.user_agent == fp2.user_agent
        assert fp1.platform == fp2.platform

    def test_fingerprint_to_dict(self):
        """Test fingerprint dictionary conversion."""
        generator = FingerprintGenerator(seed=42)
        fp = generator.generate()

        d = fp.to_dict()

        assert "user_agent" in d
        assert "viewport" in d
        assert "screen" in d
        assert "platform" in d
        assert d["viewport"]["width"] == fp.viewport_width
        assert d["viewport"]["height"] == fp.viewport_height


class TestStealthConfig:
    """Tests for the StealthConfig class."""

    def test_default_config(self):
        """Test default configuration values."""
        config = StealthConfig()

        assert config.browser_type == BrowserType.CHROMIUM
        assert config.headless is True
        assert config.proxy is None
        assert config.enable_fingerprint_rotation is True
        assert config.enable_behavior_simulation is True
        assert config.enable_canvas_protection is True
        assert config.enable_webgl_protection is True
        assert config.human_delay_min == 0.1
        assert config.human_delay_max == 0.5

    def test_custom_config(self):
        """Test custom configuration."""
        config = StealthConfig(
            browser_type=BrowserType.FIREFOX,
            headless=False,
            proxy="http://proxy:8080",
            human_delay_min=0.2,
            human_delay_max=1.0,
        )

        assert config.browser_type == BrowserType.FIREFOX
        assert config.headless is False
        assert config.proxy == "http://proxy:8080"
        assert config.human_delay_min == 0.2
        assert config.human_delay_max == 1.0
