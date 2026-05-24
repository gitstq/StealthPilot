"""
Stealth scripts - JavaScript injection scripts for browser fingerprint evasion.

These scripts are injected into each page to override browser APIs that
are commonly used for fingerprinting and bot detection.
"""

# Canvas fingerprint protection
CANVAS_PROTECTION_JS = """
// Canvas fingerprint protection - adds subtle noise to canvas operations
(function() {
    const originalToDataURL = HTMLCanvasElement.prototype.toDataURL;
    const originalToBlob = HTMLCanvasElement.prototype.toBlob;
    const originalGetImageData = CanvasRenderingContext2D.prototype.getImageData;

    // Add subtle noise to canvas data
    function addNoise(imageData) {
        if (imageData.data && imageData.data.length > 0) {
            for (let i = 0; i < imageData.data.length; i += 4) {
                // Modify alpha channel slightly (least noticeable)
                if (imageData.data[i + 3] > 0) {
                    imageData.data[i + 3] = Math.max(0, Math.min(255, imageData.data[i + 3] + (Math.random() > 0.5 ? 1 : -1)));
                }
            }
        }
        return imageData;
    }

    HTMLCanvasElement.prototype.toDataURL = function(type) {
        const context = this.getContext('2d');
        if (context) {
            try {
                const imageData = context.getImageData(0, 0, this.width, this.height);
                addNoise(imageData);
                context.putImageData(imageData, 0, 0);
            } catch(e) {}
        }
        return originalToDataURL.apply(this, arguments);
    };

    HTMLCanvasElement.prototype.toBlob = function(callback, type, quality) {
        const context = this.getContext('2d');
        if (context) {
            try {
                const imageData = context.getImageData(0, 0, this.width, this.height);
                addNoise(imageData);
                context.putImageData(imageData, 0, 0);
            } catch(e) {}
        }
        return originalToBlob.apply(this, arguments);
    };

    CanvasRenderingContext2D.prototype.getImageData = function() {
        const imageData = originalGetImageData.apply(this, arguments);
        return addNoise(imageData);
    };
})();
"""

# WebGL fingerprint protection
WEBGL_PROTECTION_JS = """
// WebGL fingerprint protection
(function() {
    const getParameter = WebGLRenderingContext.prototype.getParameter;
    const getExtension = WebGLRenderingContext.prototype.getExtension;

    WebGLRenderingContext.prototype.getParameter = function(parameter) {
        // UNMASKED_VENDOR_WEBGL
        if (parameter === 37445) {
            return '%STEALTH_WEBGL_VENDOR%';
        }
        // UNMASKED_RENDERER_WEBGL
        if (parameter === 37446) {
            return '%STEALTH_WEBGL_RENDERER%';
        }
        return getParameter.apply(this, arguments);
    };

    // Also protect WebGL2
    if (typeof WebGL2RenderingContext !== 'undefined') {
        const getParameter2 = WebGL2RenderingContext.prototype.getParameter;
        WebGL2RenderingContext.prototype.getParameter = function(parameter) {
            if (parameter === 37445) {
                return '%STEALTH_WEBGL_VENDOR%';
            }
            if (parameter === 37446) {
                return '%STEALTH_WEBGL_RENDERER%';
            }
            return getParameter2.apply(this, arguments);
        };
    }
})();
"""

# Audio fingerprint protection
AUDIO_PROTECTION_JS = """
// AudioContext fingerprint protection
(function() {
    if (typeof AudioContext === 'undefined' && typeof webkitAudioContext === 'undefined') {
        return;
    }

    const AudioCtx = typeof AudioContext !== 'undefined' ? AudioContext : webkitAudioContext;
    const originalCreateOscillator = AudioCtx.prototype.createOscillator;
    const originalCreateDynamicsCompressor = AudioCtx.prototype.createDynamicsCompressor;

    AudioCtx.prototype.createOscillator = function() {
        const oscillator = originalCreateOscillator.apply(this, arguments);
        // Add slight frequency offset to make audio fingerprint unique per session
        const originalConnect = oscillator.connect.bind(oscillator);
        oscillator.connect = function(destination, output, input) {
            try {
                if (destination && destination.gain) {
                    // Slightly modify the gain to alter the audio fingerprint
                    const originalGainValue = destination.gain.value;
                    destination.gain.value = originalGainValue * (0.9999 + Math.random() * 0.0002);
                }
            } catch(e) {}
            return originalConnect(destination, output, input);
        };
        return oscillator;
    };
})();
"""

# Font fingerprint protection
FONT_PROTECTION_JS = """
// Font enumeration protection
(function() {
    // Override document.fonts to limit exposed fonts
    if (document.fonts && document.fonts.forEach) {
        const originalForEach = document.fonts.forEach.bind(document.fonts);
        document.fonts.forEach = function(callback) {
            const filtered = [];
            originalForEach(function(font) {
                if (filtered.length < 50) {  // Limit font enumeration
                    filtered.push(font);
                }
            });
            filtered.forEach(callback);
        };
    }
})();
"""

# WebRTC IP leak protection
WEBRTC_PROTECTION_JS = """
// WebRTC IP leak protection
(function() {
    if (typeof RTCPeerConnection === 'undefined') return;

    const originalRTCPeerConnection = window.RTCPeerConnection;

    window.RTCPeerConnection = function(config, constraints) {
        // Force all ICE through the configured proxy only
        if (config && config.iceServers) {
            config.iceServers = [];
        }
        return new originalRTCPeerConnection(config, constraints);
    };

    // Copy static methods
    window.RTCPeerConnection.prototype = originalRTCPeerConnection.prototype;
    window.RTCPeerConnection.generateCertificate = originalRTCPeerConnection.generateCertificate;
})();
"""

# Navigator property override
NAVIGATION_OVERRIDE_JS = """
// Override navigator properties for fingerprint consistency
(function() {
    const props = %STEALTH_NAV_PROPS%;

    Object.defineProperties(navigator, {
        userAgent: { get: () => props.userAgent },
        platform: { get: () => props.platform },
        vendor: { get: () => props.vendor },
        language: { get: () => props.language },
        languages: { get: () => Object.freeze([...props.languages]) },
        hardwareConcurrency: { get: () => props.hardwareConcurrency },
        deviceMemory: { get: () => props.deviceMemory },
        maxTouchPoints: { get: () => props.maxTouchPoints },
        cookieEnabled: { get: () => props.cookiesEnabled },
        doNotTrack: { get: () => props.doNotTrack },
        plugins: {
            get: () => {
                const pluginData = props.plugins || [];
                class PluginArray {
                    constructor(items) { this._items = items; this.length = items.length; }
                    item(i) { return this._items[i] || null; }
                    namedItem(name) { return this._items.find(p => p.name === name) || null; }
                    [Symbol.iterator]() { return this._items[Symbol.iterator](); }
                    refresh() {}
                }
                return new PluginArray(pluginData.map(p => ({
                    name: p, description: p, filename: p + '.dll', length: 1
                })));
            }
        },
    });

    // Override screen properties
    Object.defineProperties(screen, {
        width: { get: () => props.screenWidth },
        height: { get: () => props.screenHeight },
        availWidth: { get: () => props.screenWidth },
        availHeight: { get: () => props.screenHeight - 40 },
        colorDepth: { get: () => props.colorDepth },
        pixelDepth: { get: () => props.colorDepth },
    });

    // Override timezone
    const originalDateTimeFormat = Intl.DateTimeFormat;
    Intl.DateTimeFormat = function(locales, options) {
        return new originalDateTimeFormat(
            [props.timezone, 'en-US'],
            options
        );
    };
    Intl.DateTimeFormat.prototype = originalDateTimeFormat.prototype;
    Intl.DateTimeFormat.supportedLocalesOf = originalDateTimeFormat.supportedLocalesOf;

    // Timezone offset
    const originalGetTimezoneOffset = Date.prototype.getTimezoneOffset;
    Date.prototype.getTimezoneOffset = function() {
        return props.timezoneOffset;
    };

    // Permissions override
    if (navigator.permissions) {
        const originalQuery = navigator.permissions.query.bind(navigator.permissions);
        navigator.permissions.query = function(params) {
            if (params.name === 'notifications') {
                return Promise.resolve({ state: Notification.permission });
            }
            return originalQuery(params);
        };
    }
})();
"""

# Chrome runtime detection evasion
CHROME_RUNTIME_JS = """
// Make the browser look like a regular Chrome browser
(function() {
    // Remove webdriver flag
    Object.defineProperty(navigator, 'webdriver', {
        get: () => undefined,
    });

    // Add chrome runtime (present in real Chrome)
    if (!window.chrome) {
        window.chrome = {};
    }
    if (!window.chrome.runtime) {
        window.chrome.runtime = {
            connect: function() {},
            sendMessage: function() {},
            onMessage: { addListener: function() {} },
        };
    }

    // Remove automation indicators
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;

    // Override toString for modified functions
    const nativeToString = Function.prototype.toString;
    const overriddenFns = new Map();

    Function.prototype.toString = function() {
        if (overriddenFns.has(this)) {
            return overriddenFns.get(this);
        }
        return nativeToString.call(this);
    };
})();
"""

# Iframe content window protection
IFRAME_PROTECTION_JS = """
// Prevent iframe-based fingerprinting
(function() {
    const originalContentWindow = Object.getOwnPropertyDescriptor(HTMLIFrameElement.prototype, 'contentWindow');
    if (originalContentWindow) {
        Object.defineProperty(HTMLIFrameElement.prototype, 'contentWindow', {
            get: function() {
                const win = originalContentWindow.get.call(this);
                try {
                    // Block cross-origin access to prevent fingerprint leakage
                    if (win && win.document && win.document.domain !== document.domain) {
                        return null;
                    }
                } catch(e) {
                    return null;
                }
                return win;
            }
        });
    }
})();
"""


def get_all_stealth_scripts() -> dict:
    """Get all available stealth injection scripts.

    Returns:
        Dictionary mapping script names to their JavaScript source code.
    """
    return {
        "canvas_protection": CANVAS_PROTECTION_JS,
        "webgl_protection": WEBGL_PROTECTION_JS,
        "audio_protection": AUDIO_PROTECTION_JS,
        "font_protection": FONT_PROTECTION_JS,
        "webrtc_protection": WEBRTC_PROTECTION_JS,
        "navigator_override": NAVIGATION_OVERRIDE_JS,
        "chrome_runtime": CHROME_RUNTIME_JS,
        "iframe_protection": IFRAME_PROTECTION_JS,
    }
