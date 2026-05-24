"""
StealthPilot CLI - Command-line interface for the stealth browser automation engine.

Provides commands for launching stealth browsers, running detection tests,
generating fingerprints, and managing configurations.
"""

import asyncio
import json
import sys
import logging
from typing import Optional

import typer
from typing_extensions import Annotated

from stealthpilot import __version__
from stealthpilot.fingerprint.models import BrowserType, StealthConfig
from stealthpilot.fingerprint.generator import FingerprintGenerator
from stealthpilot.core.engine import StealthBrowser
from stealthpilot.detectors.tester import DetectionTester

app = typer.Typer(
    name="stealthpilot",
    help="🦞 StealthPilot - Lightweight Anti-Detection Browser Automation Engine",
    no_args_is_help=True,
    add_completion=False,
)

logger = logging.getLogger("stealthpilot")


def _setup_logging(verbose: bool = False) -> None:
    """Configure logging level."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


@app.command()
def version():
    """Show StealthPilot version information."""
    typer.echo(f"🦞 StealthPilot v{__version__}")
    typer.echo("Lightweight Anti-Detection Browser Automation Engine")
    typer.echo(f"Python {sys.version.split()[0]}")


@app.command()
def fingerprint(
    browser: Annotated[Optional[str], typer.Option("--browser", "-b", help="Browser type (chromium/firefox/webkit)")] = None,
    count: Annotated[int, typer.Option("--count", "-n", help="Number of fingerprints to generate")] = 1,
    seed: Annotated[Optional[int], typer.Option("--seed", "-s", help="Random seed for reproducibility")] = None,
    format: Annotated[str, typer.Option("--format", "-f", help="Output format (json/table)")] = "table",
):
    """Generate realistic browser fingerprints."""
    browser_type = None
    if browser:
        try:
            browser_type = BrowserType(browser)
        except ValueError:
            typer.echo(f"❌ Invalid browser type: {browser}. Use: chromium, firefox, webkit")
            raise typer.Exit(1)

    generator = FingerprintGenerator(seed=seed)
    fingerprints = generator.generate_batch(count, browser_type)

    if format == "json":
        output = [fp.to_dict() for fp in fingerprints]
        typer.echo(json.dumps(output, indent=2, ensure_ascii=False))
    else:
        typer.echo(f"🦞 Generated {len(fingerprints)} fingerprint(s)")
        typer.echo("=" * 70)
        for i, fp in enumerate(fingerprints):
            typer.echo(f"\n📋 Fingerprint #{i + 1} (ID: {fp.get_fingerprint_id()})")
            typer.echo(f"   User Agent: {fp.user_agent[:80]}...")
            typer.echo(f"   Platform: {fp.platform}")
            typer.echo(f"   Screen: {fp.screen_width}x{fp.screen_height} @ {fp.device_pixel_ratio}x")
            typer.echo(f"   Viewport: {fp.viewport_width}x{fp.viewport_height}")
            typer.echo(f"   CPU Cores: {fp.hardware_concurrency} | Memory: {fp.device_memory}GB")
            typer.echo(f"   WebGL: {fp.webgl_renderer[:60]}...")
            typer.echo(f"   Timezone: {fp.timezone} (offset: {fp.timezone_offset})")
            typer.echo(f"   Fonts: {len(fp.font_list)} available")
            typer.echo(f"   Canvas Hash: {fp.canvas_hash}")
            typer.echo(f"   Audio Hash: {fp.audio_hash}")


@app.command()
def launch(
    url: Annotated[str, typer.Argument(help="URL to navigate to")],
    headless: Annotated[bool, typer.Option("--headed/--headless", help="Run in headed mode")] = False,
    browser: Annotated[str, typer.Option("--browser", "-b", help="Browser type")] = "chromium",
    proxy: Annotated[Optional[str], typer.Option("--proxy", "-p", help="Proxy URL")] = None,
    screenshot: Annotated[Optional[str], typer.Option("--screenshot", "-s", help="Save screenshot to file")] = None,
    output: Annotated[Optional[str], typer.Option("--output", "-o", help="Save page content to file")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Enable verbose logging")] = False,
):
    """Launch a stealth browser and navigate to a URL."""
    _setup_logging(verbose)

    try:
        browser_type = BrowserType(browser)
    except ValueError:
        typer.echo(f"❌ Invalid browser type: {browser}")
        raise typer.Exit(1)

    config = StealthConfig(
        browser_type=browser_type,
        headless=headless,
        proxy=proxy,
        enable_fingerprint_rotation=True,
        enable_behavior_simulation=True,
    )

    async def _run():
        async with StealthBrowser(config) as stealth_browser:
            typer.echo(f"🦞 StealthPilot launched (Fingerprint: {stealth_browser.fingerprint.get_fingerprint_id()})")
            typer.echo(f"🌐 Navigating to: {url}")

            page = await stealth_browser.new_page(url)

            # Wait for page to fully load
            await asyncio.sleep(2)

            title = await page.title()
            current_url = await page.url()
            typer.echo(f"📄 Page: {title}")
            typer.echo(f"🔗 URL: {current_url}")

            if screenshot:
                await page.screenshot(path=screenshot, full_page=True)
                typer.echo(f"📸 Screenshot saved: {screenshot}")

            if output:
                content = await page.content()
                with open(output, "w", encoding="utf-8") as f:
                    f.write(content)
                typer.echo(f"💾 Content saved: {output}")

            # Keep browser open for a moment in headed mode
            if not headless:
                typer.echo("⏳ Browser will close in 10 seconds...")
                await asyncio.sleep(10)

            await page.close()

    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        typer.echo("\n🛑 Browser closed by user")
    except Exception as e:
        typer.echo(f"❌ Error: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        raise typer.Exit(1)


@app.command()
def test(
    url: Annotated[str, typer.Option("--url", "-u", help="URL to test against")] = "https://bot.sannysoft.com/",
    headless: Annotated[bool, typer.Option("--headed/--headless", help="Run in headed mode")] = False,
    browser: Annotated[str, typer.Option("--browser", "-b", help="Browser type")] = "chromium",
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Enable verbose logging")] = False,
):
    """Run bot detection tests to verify stealth effectiveness."""
    _setup_logging(verbose)

    try:
        browser_type = BrowserType(browser)
    except ValueError:
        typer.echo(f"❌ Invalid browser type: {browser}")
        raise typer.Exit(1)

    config = StealthConfig(
        browser_type=browser_type,
        headless=headless,
        enable_fingerprint_rotation=True,
        enable_canvas_protection=True,
        enable_webgl_protection=True,
        enable_audio_protection=True,
        enable_font_protection=True,
        enable_webrtc_protection=True,
    )

    async def _run():
        tester = DetectionTester()

        async with StealthBrowser(config) as stealth_browser:
            typer.echo(f"🦞 Running stealth detection tests...")
            typer.echo(f"🌐 Testing against: {url}")
            typer.echo(f"🔑 Fingerprint: {stealth_browser.fingerprint.get_fingerprint_id()}")
            typer.echo("")

            page = await stealth_browser.new_page(url)
            await asyncio.sleep(3)  # Wait for page to fully load

            results = await tester.run_all_tests(page)
            report = tester.generate_report(results)

            typer.echo(report)

            await page.close()

    try:
        asyncio.run(_run())
    except Exception as e:
        typer.echo(f"❌ Error: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        raise typer.Exit(1)


@app.command()
def check(
    url: Annotated[str, typer.Argument(help="URL to check")] = "https://arh.antoinevastel.com/bots/areyouheadless",
    headless: Annotated[bool, typer.Option("--headed/--headless", help="Run in headed mode")] = False,
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Enable verbose logging")] = False,
):
    """Quick check - visit a detection test page and take a screenshot."""
    _setup_logging(verbose)

    config = StealthConfig(
        browser_type=BrowserType.CHROMIUM,
        headless=headless,
        enable_fingerprint_rotation=True,
    )

    async def _run():
        async with StealthBrowser(config) as stealth_browser:
            typer.echo(f"🦞 Quick stealth check")
            typer.echo(f"🌐 URL: {url}")

            page = await stealth_browser.new_page(url)
            await asyncio.sleep(5)

            title = await page.title()
            typer.echo(f"📄 Page title: {title}")

            # Take screenshot
            screenshot_path = "/data/user/work/stealth_check.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            typer.echo(f"📸 Screenshot saved: {screenshot_path}")

            await page.close()

    try:
        asyncio.run(_run())
    except Exception as e:
        typer.echo(f"❌ Error: {e}")
        raise typer.Exit(1)


def main():
    """Entry point for the StealthPilot CLI."""
    app()


if __name__ == "__main__":
    main()
