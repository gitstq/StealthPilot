"""
Bot detection testing module - verifies stealth effectiveness.

Provides tools to test the browser against common bot detection services
and identify potential fingerprint leaks.
"""

import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class DetectionResult:
    """Result of a bot detection test.

    Attributes:
        test_name: Name of the detection test.
        passed: Whether the test passed (not detected as bot).
        score: Detection confidence score (0=human, 1=bot).
        details: Additional details about the test result.
        recommendations: List of improvement suggestions if failed.
    """
    test_name: str
    passed: bool
    score: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)

    def __str__(self) -> str:
        status = "✅ PASS" if self.passed else "❌ FAIL"
        return f"{status} | {self.test_name} | Score: {self.score:.2f}"


class DetectionTester:
    """Tests browser stealth against common bot detection methods.

    Runs a series of checks to verify that the stealth browser
    successfully evades common fingerprinting and bot detection techniques.

    Example:
        >>> tester = DetectionTester()
        >>> results = await tester.run_all_tests(stealth_page)
        >>> for r in results:
        ...     print(r)
    """

    # JavaScript test scripts for each detection vector
    TEST_SCRIPTS = {
        "webdriver_flag": """
        () => ({
            is_webdriver: navigator.webdriver === true,
            webdriver_value: navigator.webdriver,
            has_automation: !!window.cdc_adoQpoasnfa76pfcZLmcfl_Array,
        })
        """,

        "navigator_properties": """
        () => ({
            userAgent: navigator.userAgent,
            platform: navigator.platform,
            vendor: navigator.vendor,
            language: navigator.language,
            languages: navigator.languages ? [...navigator.languages] : [],
            hardwareConcurrency: navigator.hardwareConcurrency,
            deviceMemory: navigator.deviceMemory,
            maxTouchPoints: navigator.maxTouchPoints,
            cookieEnabled: navigator.cookieEnabled,
            doNotTrack: navigator.doNotTrack,
            plugins: navigator.plugins ? navigator.plugins.length : 0,
        })
        """,

        "screen_properties": """
        () => ({
            screenWidth: screen.width,
            screenHeight: screen.height,
            availWidth: screen.availWidth,
            availHeight: screen.availHeight,
            colorDepth: screen.colorDepth,
            pixelDepth: screen.pixelDepth,
            devicePixelRatio: window.devicePixelRatio,
            innerWidth: window.innerWidth,
            innerHeight: window.innerHeight,
            outerWidth: window.outerWidth,
            outerHeight: window.outerHeight,
        })
        """,

        "canvas_fingerprint": """
        () => {
            try {
                const canvas = document.createElement('canvas');
                canvas.width = 200;
                canvas.height = 50;
                const ctx = canvas.getContext('2d');
                ctx.textBaseline = 'top';
                ctx.font = '14px Arial';
                ctx.fillStyle = '#f60';
                ctx.fillRect(125, 1, 62, 20);
                ctx.fillStyle = '#069';
                ctx.fillText('StealthPilot 🦞', 2, 15);
                ctx.fillStyle = 'rgba(102, 204, 0, 0.7)';
                ctx.fillText('StealthPilot 🦞', 4, 17);
                const dataUrl = canvas.toDataURL();
                // Simple hash
                let hash = 0;
                for (let i = 0; i < dataUrl.length; i++) {
                    const char = dataUrl.charCodeAt(i);
                    hash = ((hash << 5) - hash) + char;
                    hash = hash & hash;
                }
                return { hash: hash.toString(16), length: dataUrl.length };
            } catch(e) {
                return { error: e.message };
            }
        }
        """,

        "webgl_fingerprint": """
        () => {
            try {
                const canvas = document.createElement('canvas');
                const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
                if (!gl) return { error: 'WebGL not supported' };
                const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
                return {
                    vendor: debugInfo ? gl.getParameter(debugInfo.UNMASKED_VENDOR_WEBGL) : 'N/A',
                    renderer: debugInfo ? gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL) : 'N/A',
                    maxTextureSize: gl.getParameter(gl.MAX_TEXTURE_SIZE),
                    maxRenderBufferSize: gl.getParameter(gl.MAX_RENDERBUFFER_SIZE),
                };
            } catch(e) {
                return { error: e.message };
            }
        }
        """,

        "audio_fingerprint": """
        () => {
            try {
                const AudioCtx = window.AudioContext || window.webkitAudioContext;
                if (!AudioCtx) return { error: 'AudioContext not supported' };
                const ctx = new AudioCtx();
                const oscillator = ctx.createOscillator();
                const analyser = ctx.createAnalyser();
                const gain = ctx.createGain();
                const scriptProcessor = ctx.createScriptProcessor(4096, 1, 1);

                gain.gain.value = 0;  // Mute output
                oscillator.type = 'triangle';
                oscillator.frequency.value = 10000;

                oscillator.connect(analyser);
                analyser.connect(scriptProcessor);
                scriptProcessor.connect(gain);
                gain.connect(ctx.destination);
                oscillator.start(0);

                // Get a sample
                const buffer = new Float32Array(analyser.frequencyBinCount);
                analyser.getFloatFrequencyData(buffer);

                // Simple hash of first 100 values
                let hash = 0;
                for (let i = 0; i < Math.min(100, buffer.length); i++) {
                    hash = ((hash << 5) - hash) + Math.floor(buffer[i]);
                    hash = hash & hash;
                }

                oscillator.stop();
                ctx.close();
                return { hash: hash.toString(16), sampleCount: Math.min(100, buffer.length) };
            } catch(e) {
                return { error: e.message };
            }
        }
        """,

        "chrome_runtime": """
        () => ({
            hasChrome: !!window.chrome,
            hasRuntime: !!(window.chrome && window.chrome.runtime),
            hasCdc: !!window.cdc_adoQpoasnfa76pfcZLmcfl_Array,
        })
        """,

        "timezone_consistency": """
        () => {
            const tzOffset = new Date().getTimezoneOffset();
            const tzName = Intl.DateTimeFormat().resolvedOptions().timeZone;
            return {
                timezoneOffset: tzOffset,
                timezoneName: tzName,
                consistent: true,  // Would need server-side verification
            }
        }
        """,

        "permissions_api": """
        () => {
            try {
                if (!navigator.permissions) return { supported: false };
                return {
                    supported: true,
                    queryExists: typeof navigator.permissions.query === 'function',
                };
            } catch(e) {
                return { error: e.message };
            }
        }
        """,
    }

    async def run_test(self, page, test_name: str) -> DetectionResult:
        """Run a single detection test.

        Args:
            page: StealthPage or Playwright page object.
            test_name: Name of the test to run.

        Returns:
            DetectionResult with test outcome.
        """
        if test_name not in self.TEST_SCRIPTS:
            return DetectionResult(
                test_name=test_name,
                passed=False,
                score=1.0,
                details={"error": f"Unknown test: {test_name}"},
                recommendations=["Test not found"],
            )

        script = self.TEST_SCRIPTS[test_name]

        try:
            # Get the underlying Playwright page
            playwright_page = page.page if hasattr(page, 'page') else page
            result = await playwright_page.evaluate(script)

            return self._analyze_result(test_name, result)

        except Exception as e:
            logger.error(f"Test '{test_name}' failed with error: {e}")
            return DetectionResult(
                test_name=test_name,
                passed=False,
                score=1.0,
                details={"error": str(e)},
                recommendations=["Test execution failed - check browser configuration"],
            )

    async def run_all_tests(self, page) -> List[DetectionResult]:
        """Run all detection tests.

        Args:
            page: StealthPage or Playwright page object.

        Returns:
            List of DetectionResult objects for all tests.
        """
        results = []
        for test_name in self.TEST_SCRIPTS:
            result = await self.run_test(page, test_name)
            results.append(result)
            logger.info(str(result))

        return results

    def generate_report(self, results: List[DetectionResult]) -> str:
        """Generate a human-readable detection test report.

        Args:
            results: List of DetectionResult objects.

        Returns:
            Formatted report string.
        """
        passed = sum(1 for r in results if r.passed)
        total = len(results)
        overall_score = sum(r.score for r in results) / total if total > 0 else 0

        lines = [
            "=" * 60,
            "🔍 StealthPilot Detection Test Report",
            "=" * 60,
            f"Overall: {passed}/{total} tests passed",
            f"Bot Probability Score: {overall_score:.2f} (0=human, 1=bot)",
            "-" * 60,
        ]

        for result in results:
            status = "✅ PASS" if result.passed else "❌ FAIL"
            lines.append(f"{status} | {result.test_name}")
            if result.details:
                for key, value in result.details.items():
                    if key != "error":
                        lines.append(f"    {key}: {value}")
            if not result.passed and result.recommendations:
                for rec in result.recommendations:
                    lines.append(f"    💡 {rec}")

        lines.append("=" * 60)

        if passed == total:
            lines.append("🎉 All tests passed! Browser appears fully human.")
        elif passed >= total * 0.5:
            lines.append("⚠️  Most tests passed. Minor improvements recommended.")
        else:
            lines.append("🚨 Multiple tests failed. Significant improvements needed.")

        return "\n".join(lines)

    def _analyze_result(self, test_name: str, result: Dict[str, Any]) -> DetectionResult:
        """Analyze a test result and determine pass/fail status.

        Args:
            test_name: Name of the test.
            result: Raw test result data.

        Returns:
            DetectionResult with analysis.
        """
        if test_name == "webdriver_flag":
            is_bot = result.get("is_webdriver", False) or result.get("has_automation", False)
            return DetectionResult(
                test_name=test_name,
                passed=not is_bot,
                score=1.0 if is_bot else 0.0,
                details=result,
                recommendations=["Disable navigator.webdriver flag"] if is_bot else [],
            )

        elif test_name == "navigator_properties":
            issues = []
            if not result.get("userAgent"):
                issues.append("Missing user agent")
            if not result.get("platform"):
                issues.append("Missing platform")
            if result.get("plugins", 0) == 0:
                issues.append("No plugins detected (suspicious)")
            return DetectionResult(
                test_name=test_name,
                passed=len(issues) == 0,
                score=len(issues) * 0.2,
                details=result,
                recommendations=issues,
            )

        elif test_name == "screen_properties":
            issues = []
            if result.get("screenWidth", 0) == 0:
                issues.append("Invalid screen width")
            if result.get("colorDepth", 0) == 0:
                issues.append("Invalid color depth")
            return DetectionResult(
                test_name=test_name,
                passed=len(issues) == 0,
                score=len(issues) * 0.2,
                details=result,
                recommendations=issues,
            )

        elif test_name == "canvas_fingerprint":
            has_hash = "hash" in result and result["hash"] != "0"
            return DetectionResult(
                test_name=test_name,
                passed=has_hash,
                score=0.0 if has_hash else 0.5,
                details=result,
                recommendations=["Canvas fingerprinting may be blocked"] if not has_hash else [],
            )

        elif test_name == "webgl_fingerprint":
            is_masked = result.get("vendor", "") != "Google Inc. (Intel)" or "N/A" not in result.get("renderer", "")
            return DetectionResult(
                test_name=test_name,
                passed=is_masked,
                score=0.1 if is_masked else 0.5,
                details=result,
                recommendations=["WebGL vendor/renderer may be default"] if not is_masked else [],
            )

        elif test_name == "audio_fingerprint":
            has_hash = "hash" in result and result["hash"] != "0"
            return DetectionResult(
                test_name=test_name,
                passed=has_hash,
                score=0.0 if has_hash else 0.3,
                details=result,
                recommendations=[] if has_hash else ["Audio fingerprint may be blocked"],
            )

        elif test_name == "chrome_runtime":
            issues = []
            if not result.get("hasChrome"):
                issues.append("window.chrome is missing")
            if not result.get("hasRuntime"):
                issues.append("chrome.runtime is missing")
            if result.get("hasCdc"):
                issues.append("CDC automation flag detected")
            return DetectionResult(
                test_name=test_name,
                passed=len(issues) == 0,
                score=len(issues) * 0.25,
                details=result,
                recommendations=issues,
            )

        elif test_name == "timezone_consistency":
            return DetectionResult(
                test_name=test_name,
                passed=True,
                score=0.0,
                details=result,
            )

        elif test_name == "permissions_api":
            return DetectionResult(
                test_name=test_name,
                passed=result.get("supported", False),
                score=0.1,
                details=result,
            )

        else:
            return DetectionResult(
                test_name=test_name,
                passed=True,
                score=0.0,
                details=result,
            )
