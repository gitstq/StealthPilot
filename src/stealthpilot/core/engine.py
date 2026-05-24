"""
Core stealth browser engine - manages Playwright browser lifecycle with stealth features.
"""

import asyncio
import json
import logging
from typing import Optional, Dict, List, Any, Callable, Awaitable

from ..fingerprint.models import BrowserFingerprint, StealthConfig, BrowserType
from .scripts import get_all_stealth_scripts

logger = logging.getLogger(__name__)


class StealthBrowser:
    """Stealth browser instance wrapping Playwright with anti-detection features.

    Provides a high-level API for creating and managing stealth browser sessions
    with fingerprint injection, behavior simulation, and detection evasion.

    Example:
        >>> from stealthpilot import StealthBrowser, StealthConfig
        >>> config = StealthConfig(headless=True)
        >>> async with StealthBrowser(config) as browser:
        ...     page = await browser.new_page("https://example.com")
        ...     content = await page.content()
    """

    def __init__(self, config: Optional[StealthConfig] = None):
        """Initialize stealth browser with configuration.

        Args:
            config: Stealth configuration. Uses defaults if None.
        """
        self._config = config or StealthConfig()
        self._playwright = None
        self._browser = None
        self._context = None
        self._fingerprint: Optional[BrowserFingerprint] = None
        self._is_running = False

    @property
    def config(self) -> StealthConfig:
        """Get current stealth configuration."""
        return self._config

    @property
    def fingerprint(self) -> Optional[BrowserFingerprint]:
        """Get current active fingerprint."""
        return self._fingerprint

    @property
    def is_running(self) -> bool:
        """Check if browser is currently running."""
        return self._is_running

    async def start(self) -> None:
        """Start the stealth browser instance.

        Initializes Playwright, launches browser with stealth arguments,
        creates browser context with fingerprint injection.

        Raises:
            RuntimeError: If browser is already running.
            ImportError: If playwright is not installed.
        """
        if self._is_running:
            raise RuntimeError("Browser is already running")

        try:
            from playwright.async_api import async_playwright
        except ImportError:
            raise ImportError(
                "Playwright is required. Install it with: pip install playwright && playwright install"
            )

        # Generate or use provided fingerprint
        if self._config.fingerprint:
            self._fingerprint = self._config.fingerprint
        elif self._config.enable_fingerprint_rotation:
            from ..fingerprint.generator import FingerprintGenerator
            generator = FingerprintGenerator()
            self._fingerprint = generator.generate(self._config.browser_type)
        else:
            from ..fingerprint.generator import FingerprintGenerator
            generator = FingerprintGenerator(seed=42)
            self._fingerprint = generator.generate(self._config.browser_type)

        logger.info(f"Starting stealth browser with fingerprint: {self._fingerprint.get_fingerprint_id()}")

        # Start Playwright
        self._playwright = await async_playwright().start()

        # Build launch arguments
        launch_args = self._build_launch_args()

        # Launch browser
        browser_type_map = {
            BrowserType.CHROMIUM: self._playwright.chromium,
            BrowserType.FIREFOX: self._playwright.firefox,
            BrowserType.WEBKIT: self._playwright.webkit,
        }
        browser_launcher = browser_type_map[self._config.browser_type]

        launch_kwargs = {
            "headless": self._config.headless,
            "args": launch_args,
        }
        if self._config.proxy:
            launch_kwargs["proxy"] = {"server": self._config.proxy}

        self._browser = await browser_launcher.launch(**launch_kwargs)

        # Create context with fingerprint
        self._context = await self._create_stealth_context()

        self._is_running = True
        logger.info("Stealth browser started successfully")

    async def stop(self) -> None:
        """Stop the stealth browser and clean up resources."""
        if self._context:
            await self._context.close()
            self._context = None
        if self._browser:
            await self._browser.close()
            self._browser = None
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None

        self._is_running = False
        logger.info("Stealth browser stopped")

    async def new_page(self, url: Optional[str] = None) -> "StealthPage":
        """Create a new stealth page.

        Args:
            url: Optional URL to navigate to immediately.

        Returns:
            StealthPage instance with anti-detection features.
        """
        if not self._is_running:
            raise RuntimeError("Browser is not running. Call start() first.")

        page = await self._context.new_page()

        # Inject stealth scripts
        await self._inject_stealth_scripts(page)

        # Set extra headers
        if self._config.extra_headers:
            await page.set_extra_http_headers(self._config.extra_headers)

        stealth_page = StealthPage(page, self._config)

        if url:
            await stealth_page.goto(url)

        return stealth_page

    async def _create_stealth_context(self):
        """Create a browser context with stealth fingerprint settings."""
        fp = self._fingerprint

        context_options = {
            "viewport": {
                "width": fp.viewport_width,
                "height": fp.viewport_height,
            },
            "user_agent": fp.user_agent,
            "locale": fp.language,
            "timezone_id": fp.timezone,
            "color_scheme": "light",
            "ignore_https_errors": True,
        }

        # Set screen size
        context_options["screen"] = {
            "width": fp.screen_width,
            "height": fp.screen_height,
        }

        # Set device pixel ratio
        context_options["device_scale_factor"] = fp.device_pixel_ratio

        # Set extra HTTP headers
        headers = {
            "Accept-Language": f"{fp.language},{fp.languages[1] if len(fp.languages) > 1 else fp.language};q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Upgrade-Insecure-Requests": "1",
        }
        headers.update(self._config.extra_headers)
        context_options["extra_http_headers"] = headers

        # Configure geolocation if needed
        if self._config.enable_webrtc_protection:
            context_options["permissions"] = ["geolocation"]
            context_options["geolocation"] = {"latitude": 0, "longitude": 0, "accuracy": 100}

        context = await self._browser.new_context(**context_options)
        return context

    async def _inject_stealth_scripts(self, page) -> None:
        """Inject stealth JavaScript scripts into the page.

        Args:
            page: Playwright page object.
        """
        fp = self._fingerprint
        scripts = get_all_stealth_scripts()

        # Build navigator override properties
        nav_props = {
            "userAgent": fp.user_agent,
            "platform": fp.platform,
            "vendor": fp.vendor,
            "language": fp.language,
            "languages": fp.languages,
            "hardwareConcurrency": fp.hardware_concurrency,
            "deviceMemory": fp.device_memory,
            "maxTouchPoints": fp.max_touch_points,
            "cookiesEnabled": fp.cookies_enabled,
            "doNotTrack": fp.do_not_track,
            "screenWidth": fp.screen_width,
            "screenHeight": fp.screen_height,
            "colorDepth": fp.color_depth,
            "timezone": fp.timezone,
            "timezoneOffset": fp.timezone_offset,
            "plugins": fp.plugins,
        }

        # Inject scripts based on configuration
        injection_order = []

        if self._config.enable_canvas_protection:
            injection_order.append("canvas_protection")

        if self._config.enable_webgl_protection:
            script = scripts["webgl_protection"]
            script = script.replace("%STEALTH_WEBGL_VENDOR%", fp.webgl_vendor)
            script = script.replace("%STEALTH_WEBGL_RENDERER%", fp.webgl_renderer)
            await page.add_init_script(script)
            injection_order.append("webgl_protection")

        if self._config.enable_audio_protection:
            injection_order.append("audio_protection")

        if self._config.enable_font_protection:
            injection_order.append("font_protection")

        if self._config.enable_webrtc_protection:
            injection_order.append("webrtc_protection")

        # Always inject navigator override and chrome runtime
        nav_script = scripts["navigator_override"].replace(
            "%STEALTH_NAV_PROPS%", json.dumps(nav_props)
        )
        await page.add_init_script(nav_script)
        await page.add_init_script(scripts["chrome_runtime"])
        await page.add_init_script(scripts["iframe_protection"])

        # Inject remaining scripts
        for script_name in injection_order:
            if script_name not in ("webgl_protection", "navigator_override", "chrome_runtime", "iframe_protection"):
                await page.add_init_script(scripts[script_name])

        logger.debug(f"Injected {len(injection_order) + 3} stealth scripts")

    def _build_launch_args(self) -> List[str]:
        """Build browser launch arguments for stealth mode.

        Returns:
            List of command-line arguments for the browser.
        """
        args = [
            "--disable-blink-features=AutomationControlled",
            "--disable-features=IsolateOrigins,site-per-process",
            "--disable-site-isolation-trials",
            "--disable-web-security",
            "--disable-features=VizDisplayCompositor",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-infobars",
            "--window-size={},{}".format(
                self._fingerprint.screen_width,
                self._fingerprint.screen_height,
            ),
        ]

        if self._config.headless:
            args.extend([
                "--headless=new",
                "--hide-scrollbars",
                "--mute-audio",
            ])

        # Add user-specified launch arguments
        args.extend(self._config.launch_args)

        return args

    async def __aenter__(self) -> "StealthBrowser":
        """Async context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.stop()


class StealthPage:
    """Stealth page wrapper with human-like behavior simulation.

    Wraps a Playwright page and adds human-like interaction patterns
    including mouse movements, typing simulation, and scroll behavior.
    """

    def __init__(self, page, config: StealthConfig):
        """Initialize stealth page.

        Args:
            page: Playwright page object.
            config: Stealth configuration for behavior parameters.
        """
        self._page = page
        self._config = config

    @property
    def page(self):
        """Access the underlying Playwright page object."""
        return self._page

    async def goto(self, url: str, wait_until: str = "domcontentloaded", timeout: int = 30000) -> None:
        """Navigate to URL with human-like timing.

        Args:
            url: Target URL.
            wait_until: Navigation wait condition.
            timeout: Maximum navigation time in milliseconds.
        """
        await self._page.goto(url, wait_until=wait_until, timeout=timeout)

        # Add human-like delay after page load
        if self._config.enable_behavior_simulation:
            await self._human_delay()

    async def click(self, selector: str, delay: Optional[float] = None) -> None:
        """Click an element with human-like mouse movement.

        Args:
            selector: CSS selector for the target element.
            delay: Optional delay before click in seconds.
        """
        if self._config.enable_behavior_simulation:
            # Move mouse to element first
            await self._human_mouse_move(selector)
            if delay is None:
                delay = self._config.human_delay_min + (
                    (self._config.human_delay_max - self._config.human_delay_min)
                    * __import__('random').random()
                )
            await asyncio.sleep(delay)

        await self._page.click(selector)

    async def type_text(self, selector: str, text: str, delay: Optional[float] = None) -> None:
        """Type text with human-like speed and variation.

        Args:
            selector: CSS selector for the target input element.
            text: Text to type.
            delay: Delay between keystrokes in milliseconds.
        """
        if delay is None and self._config.enable_behavior_simulation:
            # Calculate delay from WPM: 60 WPM = ~5 chars/sec = 200ms/char
            base_delay = 60000 / (self._config.typing_speed_wpm * 5)
            delay = base_delay  # Playwright uses ms for type delay

        await self._page.fill(selector, "")
        await self._page.type(selector, text, delay=int(delay) if delay else 50)

    async def scroll(self, direction: str = "down", amount: Optional[int] = None) -> None:
        """Scroll the page with human-like behavior.

        Args:
            direction: Scroll direction ("up" or "down").
            amount: Scroll amount in pixels. Uses config default if None.
        """
        if amount is None:
            amount = self._config.scroll_step_size

        if direction == "down":
            await self._page.mouse.wheel(0, amount)
        else:
            await self._page.mouse.wheel(0, -amount)

        if self._config.enable_behavior_simulation:
            await self._human_delay(0.05, 0.2)

    async def evaluate(self, expression: str, *args) -> Any:
        """Execute JavaScript in the page context.

        Args:
            expression: JavaScript expression to evaluate.
            *args: Arguments to pass to the expression.

        Returns:
            Result of the JavaScript evaluation.
        """
        return await self._page.evaluate(expression, *args)

    async def content(self) -> str:
        """Get the page HTML content.

        Returns:
            Full HTML content of the page.
        """
        return await self._page.content()

    async def title(self) -> str:
        """Get the page title.

        Returns:
            Page title string.
        """
        return await self._page.title()

    async def url(self) -> str:
        """Get the current page URL.

        Returns:
            Current URL string.
        """
        return self._page.url

    async def screenshot(self, path: Optional[str] = None, full_page: bool = False) -> bytes:
        """Take a screenshot of the page.

        Args:
            path: File path to save the screenshot.
            full_page: Whether to capture the full scrollable page.

        Returns:
            Screenshot as bytes.
        """
        return await self._page.screenshot(path=path, full_page=full_page)

    async def query_selector(self, selector: str):
        """Find the first element matching the selector.

        Args:
            selector: CSS selector.

        Returns:
            ElementHandle or None.
        """
        return await self._page.query_selector(selector)

    async def query_selector_all(self, selector: str):
        """Find all elements matching the selector.

        Args:
            selector: CSS selector.

        Returns:
            List of ElementHandle objects.
        """
        return await self._page.query_selector_all(selector)

    async def wait_for_selector(self, selector: str, timeout: int = 30000):
        """Wait for an element matching the selector to appear.

        Args:
            selector: CSS selector.
            timeout: Maximum wait time in milliseconds.
        """
        await self._page.wait_for_selector(selector, timeout=timeout)

    async def close(self) -> None:
        """Close the page."""
        await self._page.close()

    async def _human_delay(self, min_s: Optional[float] = None, max_s: Optional[float] = None) -> None:
        """Add a random human-like delay.

        Args:
            min_s: Minimum delay in seconds.
            max_s: Maximum delay in seconds.
        """
        min_s = min_s or self._config.human_delay_min
        max_s = max_s or self._config.human_delay_max
        delay = min_s + ((max_s - min_s) * __import__('random').random())
        await asyncio.sleep(delay)

    async def _human_mouse_move(self, selector: str) -> None:
        """Move mouse to element with human-like trajectory.

        Args:
            selector: CSS selector of target element.
        """
        try:
            box = await self._page.bounding_box(selector)
            if box:
                target_x = box["x"] + box["width"] / 2
                target_y = box["y"] + box["height"] / 2

                # Get current viewport
                viewport = await self._page.evaluate("({x: window.innerWidth/2, y: window.innerHeight/2})")
                start_x = viewport["x"]
                start_y = viewport["y"]

                # Generate bezier-like mouse path
                steps = self._config.mouse_movement_speed
                for i in range(1, steps + 1):
                    progress = i / steps
                    # Ease-in-out curve
                    ease = progress * progress * (3 - 2 * progress)
                    x = start_x + (target_x - start_x) * ease
                    y = start_y + (target_y - start_y) * ease
                    # Add slight random offset
                    x += __import__('random').uniform(-2, 2)
                    y += __import__('random').uniform(-2, 2)
                    await self._page.mouse.move(x, y)
                    await asyncio.sleep(0.01)
        except Exception:
            # If mouse movement fails, just click directly
            pass
