"""
Fingerprint generator - creates realistic browser fingerprint profiles.

Generates consistent, human-like browser fingerprints with proper
correlation between properties (e.g., GPU matches OS, fonts match platform).
"""

import random
import hashlib
from typing import Optional, List, Dict, Tuple

from .models import (
    BrowserFingerprint,
    BrowserType,
    ScreenResolution,
)


# --- Realistic User Agent Templates ---

_CHROMIUM_UA_TEMPLATES = [
    # Windows Chrome
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver}.0.0.0 Safari/537.36",
    # macOS Chrome
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver}.0.0.0 Safari/537.36",
    # Linux Chrome
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver}.0.0.0 Safari/537.36",
]

_FIREFOX_UA_TEMPLATES = [
    # Windows Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:{ff_ver}) Gecko/20100101 Firefox/{ff_ver}",
    # macOS Firefox
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:{ff_ver}) Gecko/20100101 Firefox/{ff_ver}",
    # Linux Firefox
    "Mozilla/5.0 (X11; Linux x86_64; rv:{ff_ver}) Gecko/20100101 Firefox/{ff_ver}",
]

_WEBKIT_UA_TEMPLATES = [
    # macOS Safari
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{safari_ver} Safari/605.1.15",
]

# --- Platform-specific GPU configurations ---

_WINDOWS_GPUS = [
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce GTX 1060 6GB Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (NVIDIA)", "ANGLE (NVIDIA, NVIDIA GeForce GTX 1650 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (AMD)", "ANGLE (AMD, AMD Radeon RX 580 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)"),
    ("Google Inc. (Intel)", "ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)"),
]

_MACOS_GPUS = [
    ("Google Inc. (Apple)", "Apple GPU"),
    ("Google Inc. (Apple)", "Apple M1"),
    ("Google Inc. (Apple)", "Apple M1 Pro"),
    ("Google Inc. (Apple)", "Apple M2"),
    ("Google Inc. (AMD)", "AMD Radeon Pro 5500M OpenGL Engine"),
]

_LINUX_GPUS = [
    ("Google Inc. (X.Org)", "Mesa Intel(R) UHD Graphics 630 (CFL GT2)"),
    ("Google Inc. (X.Org)", "Mesa AMD RADV NAVI10 (ACO)"),
    ("Google Inc. (NVIDIA)", "NVIDIA Corporation NVIDIA GeForce GTX 1060 6GB/PCIe/SSE2"),
]

# --- Platform-specific font lists ---

_WINDOWS_FONTS = [
    "Arial", "Arial Black", "Bahnschrift", "Calibri", "Cambria", "Cambria Math",
    "Candara", "Comic Sans MS", "Consolas", "Constantia", "Corbel", "Courier New",
    "Ebrima", "Franklin Gothic Medium", "Gabriola", "Gadugi", "Georgia", "HoloLens MDL2 Assets",
    "Impact", "Ink Free", "Javanese Text", "Leelawadee UI", "Lucida Console",
    "Lucida Sans Unicode", "Malgun Gothic", "Marlett", "Microsoft Himalaya",
    "Microsoft JhengHei", "Microsoft New Tai Lue", "Microsoft PhagsPa",
    "Microsoft Sans Serif", "Microsoft Tai Le", "Microsoft YaHei",
    "Microsoft Yi Baiti", "MingLiU-ExtB", "Mongolian Baiti", "MS Gothic",
    "MS PGothic", "MS UI Gothic", "MV Boli", "Myanmar Text", "Nirmala UI",
    "Palatino Linotype", "PCmyungjo", "PMingLiU-ExtB", "Segoe MDL2 Assets",
    "Segoe Print", "Segoe Script", "Segoe UI", "Segoe UI Historic", "Segoe UI Emoji",
    "Segoe UI Symbol", "SimHei", "SimSun", "Sitka", "Sylfaen", "Symbol",
    "Tahoma", "Times New Roman", "Trebuchet MS", "Verdana", "Wingdings",
    "Yu Gothic", "Yu Mincho",
]

_MACOS_FONTS = [
    "American Typewriter", "Andale Mono", "Apple Braille", "Apple Chancery",
    "Apple Color Emoji", "Apple SD Gothic Neo", "Apple Symbols", "AppleGothic",
    "AppleMyungjo", "Arial", "Arial Black", "Arial Hebrew", "Arial Narrow",
    "Arial Rounded MT Bold", "Arial Unicode MS", "Avenir", "Avenir Next",
    "Avenir Next Condensed", "Ayuthaya", "Baghdad", "Bangla MN", "Bangla Sangam MN",
    "Baskerville", "Beirut", "Big Caslon", "Bodoni 72", "Bodoni 72 Oldstyle",
    "Bodoni Ornaments", "Bradley Hand", "Brush Script MT", "Chalkboard",
    "Chalkboard SE", "Chalkduster", "Charter", "Cochin", "Copperplate",
    "Corsiva Hebrew", "Courier", "Courier New", "Damascus", "DecoType Naskh",
    "Devanagari MT", "Devanagari Sangam MN", "Didot", "DIN Alternate",
    "DIN Condensed", "Euphemia UCAS", "Farisi", "Futura", "GB18030 Bitmap",
    "Geeza Pro", "Georgia", "Gill Sans", "Gujarati MT", "Gujarati Sangam MN",
    "Gurmukhi MN", "Gurmukhi Sangam MN", "Heiti SC", "Heiti TC", "Helvetica",
    "Helvetica Neue", "Hiragino Kaku Gothic Pro", "Hiragino Kaku Gothic ProN",
    "Hiragino Maru Gothic Pro", "Hiragino Maru Gothic ProN", "Hiragino Mincho Pro",
    "Hiragino Mincho ProN", "Hiragino Sans", "Hiragino Sans GB", "Hoefler Text",
    "Impact", "InaiMathi", "Iowan Old Style", "Kailasa", "Kannada MN",
    "Kannada Sangam MN", "Kefa", "Khmer MN", "Khmer Sangam MN", "Kohinoor Bangla",
    "Kohinoor Devanagari", "Kohinoor Gujarati", "Kohinoor Telugu", "Kokonor",
    "Krungthep", "KufiStandardGK", "Lao MN", "Lao Sangam MN", "Lucida Grande",
    "Luminari", "Malayalam MN", "Malayalam Sangam MN", "Marion", "Marker Felt",
    "Menlo", "Microsoft Sans Serif", "Mishafi", "Mishafi Gold", "Monaco",
    "Mona Lisa", "Mongolian Baiti", "Mshtakan", "Mukta Mahee", "Mukta Malar",
    "Myanmar MN", "Myanmar Sangam MN", "Nadeem", "New Peninim MT", "Noteworthy",
    "Noto Nastaliq Urdu", "Optima", "Oriya MN", "Oriya Sangam MN", "Osaka",
    "Papyrus", "PCmyungjo", "Phosphate", "PingFang HK", "PingFang SC",
    "PingFang TC", "Plantagenet Cherokee", "Raanana", "Rockwell",
    "Sathu", "Savoye LET", "Shree Devanagari 714", "SignPainter-HouseScript",
    "Silom", "Sinhala MN", "Sinhala Sangam MN", "Skia", "Snell Roundhand",
    "Songti SC", "Songti TC", "STFangsong", "STHeiti", "STIXGeneral",
    "STIXIntegralsD", "STIXIntegralsSm", "STIXIntegralsUp", "STIXIntegralsUpD",
    "STIXIntegralsUpSm", "STIXNonUnicode", "STIXSizeFiveSym", "STIXSizeFourSym",
    "STIXSizeOneSym", "STIXSizeThreeSym", "STIXSizeTwoSym", "STIXVariants",
    "STKaiti", "STSong", "Sukhumvit Set", "Symbol", "Tamil MN", "Tamil Sangam MN",
    "Telugu MN", "Telugu Sangam MN", "Thonburi", "Times", "Times New Roman",
    "Trebuchet MS", "Twemoji Mozilla", "Verdana", "Waseem", "Wawati SC",
    "Wawati TC", "Webdings", "Wingdings", "Wingdings 2", "Wingdings 3",
    "Zapf Dingbats", "Zapfino",
]

_LINUX_FONTS = [
    "Arial", "Arial Black", "Comic Sans MS", "Courier New", "DejaVu Sans",
    "DejaVu Sans Mono", "DejaVu Serif", "Georgia", "Impact", "Liberation Mono",
    "Liberation Sans", "Liberation Serif", "Noto Sans", "Noto Sans CJK SC",
    "Noto Sans Mono", "Noto Serif", "Times New Roman", "Trebuchet MS",
    "Ubuntu", "Ubuntu Mono", "Verdana", "WenQuanYi Micro Hei",
]

# --- Platform-specific timezones ---

_WINDOWS_TIMEZONES = [
    ("America/New_York", -300),
    ("America/Chicago", -360),
    ("America/Denver", -420),
    ("America/Los_Angeles", -480),
    ("Europe/London", 0),
    ("Europe/Berlin", 60),
    ("Europe/Moscow", 180),
    ("Asia/Shanghai", 480),
    ("Asia/Tokyo", 540),
    ("Australia/Sydney", 600),
]

_MACOS_TIMEZONES = [
    ("America/Los_Angeles", -480),
    ("America/New_York", -300),
    ("Europe/London", 0),
    ("Asia/Shanghai", 480),
    ("Asia/Tokyo", 540),
]

_LINUX_TIMEZONES = [
    ("UTC", 0),
    ("Europe/Berlin", 60),
    ("America/New_York", -300),
    ("Asia/Shanghai", 480),
    ("Asia/Tokyo", 540),
]

# --- Hardware configurations per platform ---

_WINDOWS_HARDWARE = [
    (4, 4, 1.0), (4, 8, 1.0), (8, 8, 1.0), (8, 16, 1.0),
    (12, 16, 1.0), (16, 16, 1.0), (16, 32, 1.0),
]

_MACOS_HARDWARE = [
    (8, 8, 2.0), (8, 16, 2.0), (10, 16, 2.0), (10, 32, 2.0),
]

_LINUX_HARDWARE = [
    (2, 4, 1.0), (4, 4, 1.0), (4, 8, 1.0), (8, 8, 1.0),
    (8, 16, 1.0), (16, 16, 1.0), (16, 32, 1.0),
]


class FingerprintGenerator:
    """Generates realistic, correlated browser fingerprint profiles.

    Ensures all fingerprint properties are internally consistent:
    GPU matches OS, fonts match platform, hardware matches typical configs, etc.
    """

    def __init__(self, seed: Optional[int] = None):
        """Initialize generator with optional seed for reproducibility.

        Args:
            seed: Random seed for deterministic fingerprint generation.
        """
        self._rng = random.Random(seed)

    def generate(self, browser_type: Optional[BrowserType] = None) -> BrowserFingerprint:
        """Generate a complete, realistic browser fingerprint.

        Args:
            browser_type: Target browser engine. If None, randomly selects one.

        Returns:
            A fully populated BrowserFingerprint with consistent properties.
        """
        if browser_type is None:
            browser_type = self._rng.choice(list(BrowserType))

        if browser_type == BrowserType.CHROMIUM:
            return self._generate_chromium()
        elif browser_type == BrowserType.FIREFOX:
            return self._generate_firefox()
        else:
            return self._generate_webkit()

    def generate_batch(self, count: int, browser_type: Optional[BrowserType] = None) -> List[BrowserFingerprint]:
        """Generate multiple unique fingerprints.

        Args:
            count: Number of fingerprints to generate.
            browser_type: Target browser engine for all fingerprints.

        Returns:
            List of unique BrowserFingerprint instances.
        """
        fingerprints = []
        seen_ids = set()
        for _ in range(count):
            fp = self.generate(browser_type)
            attempts = 0
            while fp.get_fingerprint_id() in seen_ids and attempts < 100:
                fp = self.generate(browser_type)
                attempts += 1
            seen_ids.add(fp.get_fingerprint_id())
            fingerprints.append(fp)
        return fingerprints

    def _pick(self, choices: list) -> any:
        """Pick a random item from a list using the internal RNG."""
        return self._rng.choice(choices)

    def _generate_chromium(self) -> BrowserFingerprint:
        """Generate a Chromium-based fingerprint."""
        platform_choice = self._pick(["windows", "macos", "linux"])

        if platform_choice == "windows":
            return self._generate_windows_chrome()
        elif platform_choice == "macos":
            return self._generate_macos_chrome()
        else:
            return self._generate_linux_chrome()

    def _generate_firefox(self) -> BrowserFingerprint:
        """Generate a Firefox-based fingerprint."""
        platform_choice = self._pick(["windows", "macos", "linux"])

        if platform_choice == "windows":
            return self._generate_windows_firefox()
        elif platform_choice == "macos":
            return self._generate_macos_firefox()
        else:
            return self._generate_linux_firefox()

    def _generate_webkit(self) -> BrowserFingerprint:
        """Generate a WebKit/Safari-based fingerprint (macOS only)."""
        template = self._pick(_WEBKIT_UA_TEMPLATES)
        safari_ver = self._pick(["15.6.1", "16.0", "16.1", "16.2", "16.3", "16.4", "16.5", "17.0"])
        ua = template.format(safari_ver=safari_ver)

        gpu = self._pick(_MACOS_GPUS)
        hardware = self._pick(_MACOS_HARDWARE)
        resolution = self._pick([
            ScreenResolution.MACBOOK, ScreenResolution.MACBOOK_PRO,
            ScreenResolution.FHD, ScreenResolution.QHD,
        ])
        tz = self._pick(_MACOS_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="MacIntel",
            vendor="Apple Computer, Inc.",
            app_version=f"Version/{safari_ver} Safari/605.1.15",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=30,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_MACOS_FONTS),
            plugins=["PDF Viewer Plugin"],
            do_not_track="1",
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp

    def _generate_windows_chrome(self) -> BrowserFingerprint:
        """Generate Windows + Chrome fingerprint."""
        template = self._pick(_CHROMIUM_UA_TEMPLATES[:1])  # Windows template
        chrome_ver = self._pick([120, 121, 122, 123, 124, 125, 126, 127])
        ua = template.format(chrome_ver=chrome_ver)

        gpu = self._pick(_WINDOWS_GPUS)
        hardware = self._pick(_WINDOWS_HARDWARE)
        resolution = self._pick([ScreenResolution.HD, ScreenResolution.FHD, ScreenResolution.QHD])
        tz = self._pick(_WINDOWS_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="Win32",
            vendor="Google Inc.",
            app_version=f"5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver}.0.0.0 Safari/537.36",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=24,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_WINDOWS_FONTS),
            plugins=["PDF Viewer", "Chrome PDF Viewer", "Chromium PDF Viewer"],
            do_not_track=None,
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp

    def _generate_macos_chrome(self) -> BrowserFingerprint:
        """Generate macOS + Chrome fingerprint."""
        template = self._pick(_CHROMIUM_UA_TEMPLATES[1:2])  # macOS template
        chrome_ver = self._pick([120, 121, 122, 123, 124, 125, 126, 127])
        ua = template.format(chrome_ver=chrome_ver)

        gpu = self._pick(_MACOS_GPUS)
        hardware = self._pick(_MACOS_HARDWARE)
        resolution = self._pick([
            ScreenResolution.MACBOOK, ScreenResolution.MACBOOK_PRO,
            ScreenResolution.FHD, ScreenResolution.QHD,
        ])
        tz = self._pick(_MACOS_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="MacIntel",
            vendor="Google Inc.",
            app_version=f"5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver}.0.0.0 Safari/537.36",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=30,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_MACOS_FONTS),
            plugins=["PDF Viewer", "Chrome PDF Viewer", "Chromium PDF Viewer"],
            do_not_track=None,
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp

    def _generate_linux_chrome(self) -> BrowserFingerprint:
        """Generate Linux + Chrome fingerprint."""
        template = self._pick(_CHROMIUM_UA_TEMPLATES[2:3])  # Linux template
        chrome_ver = self._pick([120, 121, 122, 123, 124, 125, 126, 127])
        ua = template.format(chrome_ver=chrome_ver)

        gpu = self._pick(_LINUX_GPUS)
        hardware = self._pick(_LINUX_HARDWARE)
        resolution = self._pick([ScreenResolution.FHD, ScreenResolution.QHD])
        tz = self._pick(_LINUX_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="Linux x86_64",
            vendor="Google Inc.",
            app_version=f"5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver}.0.0.0 Safari/537.36",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=24,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_LINUX_FONTS),
            plugins=["PDF Viewer", "Chrome PDF Viewer", "Chromium PDF Viewer"],
            do_not_track=None,
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp

    def _generate_windows_firefox(self) -> BrowserFingerprint:
        """Generate Windows + Firefox fingerprint."""
        template = self._pick(_FIREFOX_UA_TEMPLATES[:1])
        ff_ver = self._pick(["120.0", "121.0", "122.0", "123.0", "124.0", "125.0"])
        ua = template.format(ff_ver=ff_ver)

        gpu = self._pick(_WINDOWS_GPUS)
        hardware = self._pick(_WINDOWS_HARDWARE)
        resolution = self._pick([ScreenResolution.HD, ScreenResolution.FHD, ScreenResolution.QHD])
        tz = self._pick(_WINDOWS_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="Win32",
            vendor="",
            app_version="",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=24,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_WINDOWS_FONTS),
            plugins=["PDF Viewer", "Firefox PDF Viewer"],
            do_not_track="1",
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp

    def _generate_macos_firefox(self) -> BrowserFingerprint:
        """Generate macOS + Firefox fingerprint."""
        template = self._pick(_FIREFOX_UA_TEMPLATES[1:2])
        ff_ver = self._pick(["120.0", "121.0", "122.0", "123.0", "124.0", "125.0"])
        ua = template.format(ff_ver=ff_ver)

        gpu = self._pick(_MACOS_GPUS)
        hardware = self._pick(_MACOS_HARDWARE)
        resolution = self._pick([
            ScreenResolution.MACBOOK, ScreenResolution.MACBOOK_PRO,
            ScreenResolution.FHD, ScreenResolution.QHD,
        ])
        tz = self._pick(_MACOS_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="MacIntel",
            vendor="",
            app_version="",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=30,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_MACOS_FONTS),
            plugins=["PDF Viewer", "Firefox PDF Viewer"],
            do_not_track="1",
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp

    def _generate_linux_firefox(self) -> BrowserFingerprint:
        """Generate Linux + Firefox fingerprint."""
        template = self._pick(_FIREFOX_UA_TEMPLATES[2:3])
        ff_ver = self._pick(["120.0", "121.0", "122.0", "123.0", "124.0", "125.0"])
        ua = template.format(ff_ver=ff_ver)

        gpu = self._pick(_LINUX_GPUS)
        hardware = self._pick(_LINUX_HARDWARE)
        resolution = self._pick([ScreenResolution.FHD, ScreenResolution.QHD])
        tz = self._pick(_LINUX_TIMEZONES)

        fp = BrowserFingerprint(
            user_agent=ua,
            viewport_width=resolution.value[0],
            viewport_height=resolution.value[1],
            screen_width=resolution.value[0],
            screen_height=resolution.value[1],
            device_pixel_ratio=hardware[2],
            platform="Linux x86_64",
            vendor="",
            app_version="",
            hardware_concurrency=hardware[0],
            device_memory=hardware[1],
            max_touch_points=0,
            language="en-US",
            languages=["en-US", "en"],
            timezone=tz[0],
            timezone_offset=tz[1],
            color_depth=24,
            webgl_vendor=gpu[0],
            webgl_renderer=gpu[1],
            font_list=list(_LINUX_FONTS),
            plugins=["PDF Viewer", "Firefox PDF Viewer"],
            do_not_track="1",
            cookies_enabled=True,
        )
        fp.canvas_hash = hashlib.sha256(f"canvas-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        fp.audio_hash = hashlib.sha256(f"audio-{fp.get_fingerprint_id()}".encode()).hexdigest()[:16]
        return fp
