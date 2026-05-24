"""
Fingerprint data models and configuration schemas.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, List, Any
import random
import hashlib


class BrowserType(str, Enum):
    """Supported browser types for fingerprint generation."""
    CHROMIUM = "chromium"
    FIREFOX = "firefox"
    WEBKIT = "webkit"


class ScreenResolution(Enum):
    """Common screen resolutions for fingerprint profiles."""
    HD = (1366, 768)
    FHD = (1920, 1080)
    QHD = (2560, 1440)
    UHD = (3840, 2160)
    MACBOOK = (1440, 900)
    MACBOOK_PRO = (1680, 1050)
    MACBOOK_AIR = (1280, 800)


@dataclass
class BrowserFingerprint:
    """Complete browser fingerprint profile.

    Attributes:
        user_agent: Browser user agent string.
        viewport_width: Viewport width in pixels.
        viewport_height: Viewport height in pixels.
        screen_width: Screen width in pixels.
        screen_height: Screen height in pixels.
        device_pixel_ratio: Device pixel ratio.
        platform: Operating system platform string.
        vendor: Browser vendor string.
        app_version: Application version string.
        hardware_concurrency: Number of CPU cores reported.
        device_memory: Device memory in GB.
        max_touch_points: Maximum touch points.
        language: Primary browser language.
        languages: List of preferred languages.
        timezone: Timezone identifier.
        timezone_offset: Timezone offset in minutes.
        color_depth: Color depth in bits.
        webgl_vendor: WebGL vendor string.
        webgl_renderer: WebGL renderer string.
        canvas_hash: Expected canvas fingerprint hash.
        audio_hash: Expected audio fingerprint hash.
        font_list: List of available fonts.
        plugins: List of browser plugins.
        do_not_track: DNT header value.
        cookies_enabled: Whether cookies are enabled.
    """
    user_agent: str = ""
    viewport_width: int = 1920
    viewport_height: int = 1080
    screen_width: int = 1920
    screen_height: int = 1080
    device_pixel_ratio: float = 1.0
    platform: str = "Win32"
    vendor: str = "Google Inc."
    app_version: str = ""
    hardware_concurrency: int = 8
    device_memory: int = 8
    max_touch_points: int = 0
    language: str = "en-US"
    languages: List[str] = field(default_factory=lambda: ["en-US", "en"])
    timezone: str = "America/New_York"
    timezone_offset: int = -300
    color_depth: int = 24
    webgl_vendor: str = "Google Inc. (NVIDIA)"
    webgl_renderer: str = "ANGLE (NVIDIA, NVIDIA GeForce GTX 1060 Direct3D11 vs_5_0 ps_5_0)"
    canvas_hash: str = ""
    audio_hash: str = ""
    font_list: List[str] = field(default_factory=list)
    plugins: List[str] = field(default_factory=list)
    do_not_track: Optional[str] = None
    cookies_enabled: bool = True

    def get_fingerprint_id(self) -> str:
        """Generate a unique identifier for this fingerprint profile."""
        raw = f"{self.user_agent}|{self.viewport_width}x{self.viewport_height}|{self.platform}|{self.webgl_renderer}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def to_dict(self) -> Dict[str, Any]:
        """Convert fingerprint to dictionary format."""
        return {
            "user_agent": self.user_agent,
            "viewport": {"width": self.viewport_width, "height": self.viewport_height},
            "screen": {"width": self.screen_width, "height": self.screen_height},
            "device_pixel_ratio": self.device_pixel_ratio,
            "platform": self.platform,
            "vendor": self.vendor,
            "hardware_concurrency": self.hardware_concurrency,
            "device_memory": self.device_memory,
            "max_touch_points": self.max_touch_points,
            "language": self.language,
            "languages": self.languages,
            "timezone": self.timezone,
            "color_depth": self.color_depth,
            "webgl_vendor": self.webgl_vendor,
            "webgl_renderer": self.webgl_renderer,
            "do_not_track": self.do_not_track,
            "cookies_enabled": self.cookies_enabled,
        }


@dataclass
class StealthConfig:
    """Global stealth configuration.

    Attributes:
        browser_type: Target browser engine.
        headless: Whether to run in headless mode.
        proxy: Proxy server URL (e.g., "http://user:pass@host:port").
        fingerprint: Browser fingerprint profile (None = auto-generate).
        enable_fingerprint_rotation: Rotate fingerprint on each launch.
        enable_behavior_simulation: Simulate human-like interactions.
        enable_canvas_protection: Protect against canvas fingerprinting.
        enable_webgl_protection: Protect against WebGL fingerprinting.
        enable_audio_protection: Protect against audio fingerprinting.
        enable_font_protection: Obfuscate available font enumeration.
        enable_webrtc_protection: Block WebRTC IP leaks.
        enable_cookie_stealth: Manage cookies to avoid tracking.
        human_delay_min: Minimum random delay in seconds for actions.
        human_delay_max: Maximum random delay in seconds for actions.
        mouse_movement_speed: Mouse movement speed (pixels per step).
        typing_speed_wpm: Simulated typing speed in words per minute.
        scroll_step_size: Scroll step size in pixels.
        extra_headers: Additional HTTP headers to set.
        launch_args: Additional browser launch arguments.
    """
    browser_type: BrowserType = BrowserType.CHROMIUM
    headless: bool = True
    proxy: Optional[str] = None
    fingerprint: Optional[BrowserFingerprint] = None
    enable_fingerprint_rotation: bool = True
    enable_behavior_simulation: bool = True
    enable_canvas_protection: bool = True
    enable_webgl_protection: bool = True
    enable_audio_protection: bool = True
    enable_font_protection: bool = True
    enable_webrtc_protection: bool = True
    enable_cookie_stealth: bool = True
    human_delay_min: float = 0.1
    human_delay_max: float = 0.5
    mouse_movement_speed: int = 5
    typing_speed_wpm: int = 60
    scroll_step_size: int = 100
    extra_headers: Dict[str, str] = field(default_factory=dict)
    launch_args: List[str] = field(default_factory=list)
