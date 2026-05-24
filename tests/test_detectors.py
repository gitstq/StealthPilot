"""
Tests for StealthPilot detection tester.
"""

import pytest
from stealthpilot.detectors.tester import DetectionTester, DetectionResult


class TestDetectionResult:
    """Tests for DetectionResult."""

    def test_pass_result_str(self):
        """Test string representation of passing result."""
        result = DetectionResult(test_name="test", passed=True, score=0.0)
        assert "✅ PASS" in str(result)
        assert "test" in str(result)

    def test_fail_result_str(self):
        """Test string representation of failing result."""
        result = DetectionResult(test_name="test", passed=False, score=0.8)
        assert "❌ FAIL" in str(result)


class TestDetectionTester:
    """Tests for DetectionTester."""

    def test_generate_report_all_pass(self):
        """Test report generation when all tests pass."""
        tester = DetectionTester()
        results = [
            DetectionResult("test1", passed=True, score=0.0),
            DetectionResult("test2", passed=True, score=0.0),
        ]

        report = tester.generate_report(results)
        assert "2/2 tests passed" in report
        assert "All tests passed" in report

    def test_generate_report_partial_fail(self):
        """Test report generation with partial failures."""
        tester = DetectionTester()
        results = [
            DetectionResult("test1", passed=True, score=0.0),
            DetectionResult("test2", passed=False, score=0.5, recommendations=["Fix it"]),
        ]

        report = tester.generate_report(results)
        assert "1/2 tests passed" in report
        assert "Minor improvements" in report

    def test_generate_report_all_fail(self):
        """Test report generation when all tests fail."""
        tester = DetectionTester()
        results = [
            DetectionResult("test1", passed=False, score=1.0),
            DetectionResult("test2", passed=False, score=1.0),
        ]

        report = tester.generate_report(results)
        assert "0/2 tests passed" in report
        assert "Significant improvements" in report

    def test_analyze_webdriver_result(self):
        """Test webdriver detection analysis."""
        tester = DetectionTester()

        # Bot detected
        result = tester._analyze_result("webdriver_flag", {"is_webdriver": True, "has_automation": False})
        assert result.passed is False
        assert result.score == 1.0

        # Human
        result = tester._analyze_result("webdriver_flag", {"is_webdriver": False, "has_automation": False})
        assert result.passed is True
        assert result.score == 0.0

    def test_analyze_chrome_runtime(self):
        """Test chrome runtime analysis."""
        tester = DetectionTester()

        # Good
        result = tester._analyze_result("chrome_runtime", {"hasChrome": True, "hasRuntime": True, "hasCdc": False})
        assert result.passed is True

        # Bad - missing chrome
        result = tester._analyze_result("chrome_runtime", {"hasChrome": False, "hasRuntime": False, "hasCdc": False})
        assert result.passed is False

        # Bad - CDC detected
        result = tester._analyze_result("chrome_runtime", {"hasChrome": True, "hasRuntime": True, "hasCdc": True})
        assert result.passed is False

    def test_analyze_navigator(self):
        """Test navigator properties analysis."""
        tester = DetectionTester()

        # Good
        result = tester._analyze_result("navigator_properties", {
            "userAgent": "Mozilla/5.0...",
            "platform": "Win32",
            "plugins": 3,
        })
        assert result.passed is True

        # Bad - missing UA
        result = tester._analyze_result("navigator_properties", {
            "userAgent": "",
            "platform": "Win32",
            "plugins": 3,
        })
        assert result.passed is False

    def test_analyze_screen(self):
        """Test screen properties analysis."""
        tester = DetectionTester()

        # Good
        result = tester._analyze_result("screen_properties", {
            "screenWidth": 1920,
            "screenHeight": 1080,
            "colorDepth": 24,
        })
        assert result.passed is True

        # Bad
        result = tester._analyze_result("screen_properties", {
            "screenWidth": 0,
            "screenHeight": 0,
            "colorDepth": 0,
        })
        assert result.passed is False

    def test_unknown_test(self):
        """Test handling of unknown test names."""
        tester = DetectionTester()
        result = tester._analyze_result("unknown_test", {})
        assert result.passed is True  # Unknown tests default to pass
