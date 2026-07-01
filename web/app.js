/**
 * PoetSteg — Code Poetry Steganography
 * =====================================
 * Pure JavaScript (ES6+) implementation of 6-channel steganographic
 * encoding/decoding, bit-for-bit compatible with the Python PoetSteg library.
 *
 * Channels:
 *   0 — Trailing whitespace (2 bits per non-blank line)
 *   1 — Variable naming case (camelCase=0, snake_case=1)
 *   2 — Operator spacing (spaces=0, no-spaces=1)
 *   3 — Blank line count (1 blank=0, 2 blanks=1)
 *   4 — Quote style (single=0, double=1)
 *   5 — Comment indentation (base=0, base+4=1)
 *
 * No external dependencies.  All algorithms produce identical output to the
 * Python poetsteg library.
 */

// ============================================================================
// 1. UTILITY FUNCTIONS
// ============================================================================

/**
 * CRC-16-CCITT (XMODEM variant).
 * Polynomial 0x1021, initial value 0xFFFF.
 * Takes a Uint8Array, returns a 16-bit integer (0–65535).
 */
function crc16(data) {
    let crc = 0xFFFF;
    for (let i = 0; i < data.length; i++) {
        crc ^= (data[i] << 8);
        for (let j = 0; j < 8; j++) {
            if (crc & 0x8000) {
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF;
            } else {
                crc = (crc << 1) & 0xFFFF;
            }
        }
    }
    return crc;
}

/**
 * Convert the lowest `numBits` of `value` to an array of 0/1,
 * most-significant-bit first.
 */
function intToBits(value, numBits) {
    const mask = (1 << numBits) - 1;
    value &= mask;
    const bits = new Array(numBits);
    for (let i = 0; i < numBits; i++) {
        bits[i] = (value >> (numBits - 1 - i)) & 1;
    }
    return bits;
}

/**
 * Convert an array of bits (MSB first) to an integer.
 */
function bitsToInt(bits) {
    let value = 0;
    for (let i = 0; i < bits.length; i++) {
        value = (value << 1) | bits[i];
    }
    return value;
}

/**
 * Group bits into 8-bit bytes (MSB first per byte).
 * Zero-pads the last byte on the right (LSB side).
 * Returns a Uint8Array.
 */
function bitsToBytes(bits) {
    const result = [];
    for (let i = 0; i < bits.length; i += 8) {
        let chunk = bits.slice(i, i + 8);
        if (chunk.length < 8) {
            chunk = chunk.concat(new Array(8 - chunk.length).fill(0));
        }
        result.push(bitsToInt(chunk));
    }
    return new Uint8Array(result);
}

/**
 * Convert a Uint8Array to a flat array of bits (MSB first per byte).
 */
function bytesToBits(data) {
    const bits = [];
    for (let i = 0; i < data.length; i++) {
        const byteBits = intToBits(data[i], 8);
        for (let j = 0; j < byteBits.length; j++) {
            bits.push(byteBits[j]);
        }
    }
    return bits;
}

/**
 * Standard Base64 encode (Uint8Array → string).
 */
function base64Encode(data) {
    let binary = '';
    for (let i = 0; i < data.length; i++) {
        binary += String.fromCharCode(data[i]);
    }
    return btoa(binary);
}

/**
 * Standard Base64 decode (string → Uint8Array).
 */
function base64Decode(str) {
    const binary = atob(str);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }
    return bytes;
}

/**
 * Encode a string to UTF-8 bytes (Uint8Array).
 */
function encodeUTF8(str) {
    return new TextEncoder().encode(str);
}

/**
 * Decode UTF-8 bytes (Uint8Array) to a string.
 */
function decodeUTF8(bytes) {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
}

/**
 * Escape special regex characters in a string.
 */
function _escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// ============================================================================
// 2. POEM TEMPLATES
// ============================================================================

const POEM_TEMPLATES = {

    moonlight: {
        theme: "moonlight",
        title: "Moonlight Algorithm / 月光算法",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "moonlight spills across the keyboard", indent: 0 },
            { type: "comment", text: "like a silent, weightless snow", indent: 0 },
            { type: "function_def", name: "moonlightAlgorithm", params: "", indent: 0 },
            { type: "comment", text: "it covers every silence", indent: 4 },
            { type: "assign", var: "isQuiet", value: "True", indent: 4 },
            { type: "assign", var: "shadowDepth", value: "0", indent: 4 },
            { type: "assign", var: "echoCount", value: "0", indent: 4 },
            { type: "comment", text: "while I am waiting here", indent: 4 },
            { type: "while", condition: "isQuiet", indent: 4 },
            { type: "comment", text: "time is a perfect circle", indent: 8 },
            { type: "assign", var: "echoCount", value: "echoCount + 1", indent: 8 },
            { type: "if", condition: "echoCount > 3", indent: 8 },
            { type: "assign", var: "isQuiet", value: "False", indent: 12 },
            { type: "comment", text: "shattered on the enter key", indent: 12 },
            { type: "string_assign", var: "moonWhisper", value: "sleep", indent: 4 },
            { type: "string_assign", var: "secretWord", value: "dream", indent: 4 },
            { type: "return_stmt", value: "shadowDepth", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "the one who calls the moonlight", indent: 0 },
            { type: "comment", text: "does not know they are the moonlight", indent: 0 },
            { type: "assign", var: "finalAnswer", value: "moonlightAlgorithm()", indent: 0 },
            { type: "assign", var: "moonPhase", value: "finalAnswer", indent: 0 },
            { type: "comment", text: "in the blinking cursor we completed", indent: 0 },
            { type: "comment", text: "one full and perfect breath", indent: 0 }
        ]
    },

    ocean: {
        theme: "ocean",
        title: "Deep Water Loop / 深海循环",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "the ocean remembers every shipwreck", indent: 0 },
            { type: "comment", text: "as a lullaby it hums at depth", indent: 0 },
            { type: "function_def", name: "oceanMemory", params: "", indent: 0 },
            { type: "comment", text: "salt becomes the syntax of longing", indent: 4 },
            { type: "assign", var: "waveCount", value: "0", indent: 4 },
            { type: "assign", var: "tideLevel", value: "1", indent: 4 },
            { type: "assign", var: "lostSailor", value: "0", indent: 4 },
            { type: "comment", text: "we dive into the unknown depth", indent: 4 },
            { type: "for", iter_target: "i", range: "range(0, 7)", indent: 4 },
            { type: "assign", var: "waveCount", value: "waveCount + tideLevel", indent: 8 },
            { type: "if", condition: "waveCount > 5", indent: 8 },
            { type: "assign", var: "tideLevel", value: "tideLevel * 2", indent: 12 },
            { type: "comment", text: "the abyss stares back in binary", indent: 8 },
            { type: "string_assign", var: "oceanSaying", value: "come home", indent: 4 },
            { type: "string_assign", var: "deepPromise", value: "forever", indent: 4 },
            { type: "return_stmt", value: "lostSailor + waveCount", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "every tide is a function call", indent: 0 },
            { type: "comment", text: "returning what we never knew we sent", indent: 0 },
            { type: "assign", var: "shoreLine", value: "oceanMemory()", indent: 0 },
            { type: "assign", var: "finalTide", value: "shoreLine", indent: 0 },
            { type: "comment", text: "listen: the waves compile themselves", indent: 0 }
        ]
    },

    code: {
        theme: "code",
        title: "Source / 源代码",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "we are made of source code", indent: 0 },
            { type: "comment", text: "compiled from starlight and error messages", indent: 0 },
            { type: "function_def", name: "compileHeart", params: "", indent: 0 },
            { type: "comment", text: "our syntax is borrowed from the void", indent: 4 },
            { type: "assign", var: "bugCount", value: "0", indent: 4 },
            { type: "assign", var: "patchLevel", value: "1", indent: 4 },
            { type: "assign", var: "graceFlag", value: "True", indent: 4 },
            { type: "comment", text: "every loop is a prayer", indent: 4 },
            { type: "while", condition: "graceFlag", indent: 4 },
            { type: "assign", var: "bugCount", value: "bugCount + patchLevel", indent: 8 },
            { type: "if", condition: "bugCount >= 3", indent: 8 },
            { type: "assign", var: "graceFlag", value: "False", indent: 12 },
            { type: "comment", text: "even bugs are a kind of mercy", indent: 12 },
            { type: "string_assign", var: "errorSong", value: "segfault", indent: 4 },
            { type: "string_assign", var: "encryptedWish", value: "compile", indent: 4 },
            { type: "return_stmt", value: "bugCount", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "when the program ends", indent: 0 },
            { type: "comment", text: "we become the source again", indent: 0 },
            { type: "assign", var: "finalBuild", value: "compileHeart()", indent: 0 },
            { type: "assign", var: "binarySoul", value: "finalBuild", indent: 0 },
            { type: "comment", text: "always version 0.0.1 of ourselves", indent: 0 },
            { type: "comment", text: "never quite ready for release", indent: 0 }
        ]
    },

    silence: {
        theme: "silence",
        title: "The Quiet Exception / 静默异常",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "silence is not the absence of sound", indent: 0 },
            { type: "comment", text: "it is the presence of listening", indent: 0 },
            { type: "function_def", name: "catchSilence", params: "", indent: 0 },
            { type: "comment", text: "between two heartbeats a universe", indent: 4 },
            { type: "assign", var: "hushDepth", value: "0", indent: 4 },
            { type: "assign", var: "stillPoint", value: "1", indent: 4 },
            { type: "assign", var: "breathSpan", value: "0", indent: 4 },
            { type: "comment", text: "we measure quiet in held breaths", indent: 4 },
            { type: "for", iter_target: "k", range: "range(0, 5)", indent: 4 },
            { type: "assign", var: "hushDepth", value: "hushDepth + stillPoint", indent: 8 },
            { type: "if", condition: "hushDepth == 3", indent: 8 },
            { type: "assign", var: "stillPoint", value: "stillPoint + 1", indent: 12 },
            { type: "comment", text: "the pause between two notes is music", indent: 8 },
            { type: "string_assign", var: "muteColor", value: "white", indent: 4 },
            { type: "string_assign", var: "quietShape", value: "circle", indent: 4 },
            { type: "return_stmt", value: "breathSpan + hushDepth", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "some silences are louder than screams", indent: 0 },
            { type: "comment", text: "they are the exceptions we never catch", indent: 0 },
            { type: "assign", var: "quietResult", value: "catchSilence()", indent: 0 },
            { type: "assign", var: "echoAnswer", value: "quietResult", indent: 0 },
            { type: "comment", text: "in the static we found a signal", indent: 0 }
        ]
    },

    time: {
        theme: "time",
        title: "Clock Recursion / 时间递归",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "every second is a recursive call", indent: 0 },
            { type: "comment", text: "to the same function we never wrote", indent: 0 },
            { type: "function_def", name: "timeLoop", params: "", indent: 0 },
            { type: "comment", text: "the past is just a cached result", indent: 4 },
            { type: "assign", var: "hourGlass", value: "0", indent: 4 },
            { type: "assign", var: "clockTick", value: "1", indent: 4 },
            { type: "assign", var: "memoryLeak", value: "0", indent: 4 },
            { type: "comment", text: "we are always waiting for a timeout", indent: 4 },
            { type: "while", condition: "hourGlass < 4", indent: 4 },
            { type: "assign", var: "hourGlass", value: "hourGlass + clockTick", indent: 8 },
            { type: "assign", var: "memoryLeak", value: "memoryLeak + 1", indent: 8 },
            { type: "comment", text: "the stack grows deeper every dawn", indent: 8 },
            { type: "if", condition: "memoryLeak >= 2", indent: 8 },
            { type: "assign", var: "clockTick", value: "clockTick + 1", indent: 12 },
            { type: "string_assign", var: "futureEcho", value: "again", indent: 4 },
            { type: "string_assign", var: "pastWhisper", value: "once", indent: 4 },
            { type: "return_stmt", value: "memoryLeak", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "time does not pass, it accumulates", indent: 0 },
            { type: "comment", text: "like uncollected garbage in the heap", indent: 0 },
            { type: "assign", var: "dayCount", value: "timeLoop()", indent: 0 },
            { type: "assign", var: "infinityEdge", value: "dayCount", indent: 0 },
            { type: "comment", text: "the clock has no base case", indent: 0 },
            { type: "comment", text: "only an endless recursion toward morning", indent: 0 }
        ]
    },

    starlight: {
        theme: "starlight",
        title: "Light-Year Function / 光年函数",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "every star is a distant variable", indent: 0 },
            { type: "comment", text: "assigned a value before we were born", indent: 0 },
            { type: "function_def", name: "starLight", params: "", indent: 0 },
            { type: "comment", text: "we receive their light like old email", indent: 4 },
            { type: "assign", var: "lightYears", value: "0", indent: 4 },
            { type: "assign", var: "starCount", value: "1", indent: 4 },
            { type: "assign", var: "cosmosBreadth", value: "0", indent: 4 },
            { type: "comment", text: "counting photons is a kind of prayer", indent: 4 },
            { type: "for", iter_target: "n", range: "range(0, 6)", indent: 4 },
            { type: "assign", var: "lightYears", value: "lightYears + starCount", indent: 8 },
            { type: "if", condition: "lightYears > 3", indent: 8 },
            { type: "assign", var: "starCount", value: "starCount * 2", indent: 12 },
            { type: "comment", text: "the universe expands in logarithmic time", indent: 8 },
            { type: "string_assign", var: "starlightName", value: "vega", indent: 4 },
            { type: "string_assign", var: "nebulaSong", value: "pulse", indent: 4 },
            { type: "return_stmt", value: "cosmosBreadth + lightYears", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "when you look up at the night sky", indent: 0 },
            { type: "comment", text: "you are debugging the universe", indent: 0 },
            { type: "assign", var: "galaxyResult", value: "starLight()", indent: 0 },
            { type: "assign", var: "photonPath", value: "galaxyResult", indent: 0 },
            { type: "comment", text: "the light that reaches us is always", indent: 0 },
            { type: "comment", text: "a few million years out of date", indent: 0 }
        ]
    },

    memory: {
        theme: "memory",
        title: "RAM Nostalgia / 内存往事",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "memories are allocated on the heap", indent: 0 },
            { type: "comment", text: "but nobody ever calls free()", indent: 0 },
            { type: "function_def", name: "memoryTrace", params: "", indent: 0 },
            { type: "comment", text: "fragments of then stored in registers", indent: 4 },
            { type: "assign", var: "rememberedDays", value: "0", indent: 4 },
            { type: "assign", var: "forgetRate", value: "1", indent: 4 },
            { type: "assign", var: "ghostCount", value: "0", indent: 4 },
            { type: "comment", text: "the past is a linked list of ghosts", indent: 4 },
            { type: "while", condition: "rememberedDays < 5", indent: 4 },
            { type: "assign", var: "rememberedDays", value: "rememberedDays + forgetRate", indent: 8 },
            { type: "assign", var: "ghostCount", value: "ghostCount + 1", indent: 8 },
            { type: "comment", text: "each pointer leads to another absence", indent: 8 },
            { type: "if", condition: "ghostCount >= 2", indent: 8 },
            { type: "assign", var: "forgetRate", value: "forgetRate + 1", indent: 12 },
            { type: "string_assign", var: "oldAddress", value: "kitchen", indent: 4 },
            { type: "string_assign", var: "oldPhoto", value: "summer", indent: 4 },
            { type: "return_stmt", value: "ghostCount", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "some addresses still compile", indent: 0 },
            { type: "comment", text: "though the houses were torn down", indent: 0 },
            { type: "assign", var: "nostalgiaSum", value: "memoryTrace()", indent: 0 },
            { type: "assign", var: "fadingLight", value: "nostalgiaSum", indent: 0 },
            { type: "comment", text: "memory is the only language", indent: 0 },
            { type: "comment", text: "that runs without an interpreter", indent: 0 }
        ]
    },

    dream: {
        theme: "dream",
        title: "Dream Thread / 梦境线程",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "dreams are threads spawned at midnight", indent: 0 },
            { type: "comment", text: "running in parallel with the waking world", indent: 0 },
            { type: "function_def", name: "dreamThread", params: "", indent: 0 },
            { type: "comment", text: "the subconscious has no type checker", indent: 4 },
            { type: "assign", var: "dreamDepth", value: "0", indent: 4 },
            { type: "assign", var: "lucidFlag", value: "True", indent: 4 },
            { type: "assign", var: "wakeBorder", value: "0", indent: 4 },
            { type: "comment", text: "falling is just a recursive descent", indent: 4 },
            { type: "while", condition: "lucidFlag", indent: 4 },
            { type: "assign", var: "dreamDepth", value: "dreamDepth + 1", indent: 8 },
            { type: "if", condition: "dreamDepth > 3", indent: 8 },
            { type: "assign", var: "lucidFlag", value: "False", indent: 12 },
            { type: "comment", text: "waking up is an unhandled exception", indent: 12 },
            { type: "string_assign", var: "dreamColor", value: "amber", indent: 4 },
            { type: "string_assign", var: "nightSignal", value: "sleep", indent: 4 },
            { type: "return_stmt", value: "wakeBorder + dreamDepth", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "every morning the thread pool resets", indent: 0 },
            { type: "comment", text: "but some dreams refuse to join()", indent: 0 },
            { type: "assign", var: "dawnResult", value: "dreamThread()", indent: 0 },
            { type: "assign", var: "wakingState", value: "dawnResult", indent: 0 },
            { type: "comment", text: "between sleep and awake there is a", indent: 0 },
            { type: "comment", text: "race condition we call consciousness", indent: 0 }
        ]
    },

    city: {
        theme: "city",
        title: "Urban Stack / 城市堆栈",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "the city is a stack of lighted windows", indent: 0 },
            { type: "comment", text: "each one a function waiting to return", indent: 0 },
            { type: "function_def", name: "cityPulse", params: "", indent: 0 },
            { type: "comment", text: "traffic lights blink in semaphore", indent: 4 },
            { type: "assign", var: "streetCount", value: "0", indent: 4 },
            { type: "assign", var: "neonLevel", value: "1", indent: 4 },
            { type: "assign", var: "crowdFlow", value: "0", indent: 4 },
            { type: "comment", text: "we route our lives through intersections", indent: 4 },
            { type: "for", iter_target: "j", range: "range(0, 6)", indent: 4 },
            { type: "assign", var: "streetCount", value: "streetCount + neonLevel", indent: 8 },
            { type: "if", condition: "streetCount >= 4", indent: 8 },
            { type: "assign", var: "neonLevel", value: "neonLevel + 1", indent: 12 },
            { type: "comment", text: "every alley is an unoptimized path", indent: 8 },
            { type: "string_assign", var: "subwayLine", value: "blue", indent: 4 },
            { type: "string_assign", var: "rooftopCode", value: "42nd", indent: 4 },
            { type: "return_stmt", value: "crowdFlow + streetCount", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "at 3am even the skyline idles", indent: 0 },
            { type: "comment", text: "but the packets never stop flowing", indent: 0 },
            { type: "assign", var: "metroPulse", value: "cityPulse()", indent: 0 },
            { type: "assign", var: "skylineSum", value: "metroPulse", indent: 0 },
            { type: "comment", text: "we are all just IP addresses", indent: 0 },
            { type: "comment", text: "seeking a subnet to call home", indent: 0 }
        ]
    },

    freedom: {
        theme: "freedom",
        title: "Open Source / 开源",
        code_type: "python",
        code_lines: [
            { type: "comment", text: "freedom is a public method", indent: 0 },
            { type: "comment", text: "inherited by every breathing thing", indent: 0 },
            { type: "function_def", name: "unshackle", params: "", indent: 0 },
            { type: "comment", text: "break the access modifiers of fear", indent: 4 },
            { type: "assign", var: "chainCount", value: "4", indent: 4 },
            { type: "assign", var: "brokenLinks", value: "0", indent: 4 },
            { type: "assign", var: "skyWidth", value: "1", indent: 4 },
            { type: "comment", text: "every cage is just a scope block", indent: 4 },
            { type: "while", condition: "chainCount > 0", indent: 4 },
            { type: "assign", var: "chainCount", value: "chainCount - 1", indent: 8 },
            { type: "assign", var: "brokenLinks", value: "brokenLinks + 1", indent: 8 },
            { type: "if", condition: "brokenLinks >= 2", indent: 8 },
            { type: "assign", var: "skyWidth", value: "skyWidth * 2", indent: 12 },
            { type: "comment", text: "the horizon has no curly braces", indent: 8 },
            { type: "string_assign", var: "freeSong", value: "wind", indent: 4 },
            { type: "string_assign", var: "openPath", value: "flight", indent: 4 },
            { type: "return_stmt", value: "brokenLinks * skyWidth", indent: 4 },
            { type: "blank", count: 1 },
            { type: "comment", text: "open source your sorrow", indent: 0 },
            { type: "comment", text: "let the world fork your joy", indent: 0 },
            { type: "assign", var: "libertySum", value: "unshackle()", indent: 0 },
            { type: "assign", var: "wideHorizon", value: "libertySum", indent: 0 },
            { type: "comment", text: "the only license we need", indent: 0 },
            { type: "comment", text: "is written in our own breath", indent: 0 }
        ]
    }
};

// ============================================================================
// 3. CHANNEL HELPERS
// ============================================================================

const _SPACED_OPERATORS = ["==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "=", "<", ">"];

/**
 * Return true if name has no underscores (treated as camelCase, even if
 * all-lowercase — this matches Python's _is_camel_case in the decoder).
 */
function _isCamelCase(name) {
    return !name.includes('_');
}

/**
 * Return true if name contains both upper- and lower-case letters.
 * Single-word names (all-lowercase or all-uppercase) are invariant under
 * camel/snake conversion, so we skip channel 1 for them.
 */
function _isMultiWord(name) {
    return /[A-Z]/.test(name) && /[a-z]/.test(name);
}

/**
 * Convert camelCase to snake_case.
 * E.g. "shadowDepth" → "shadow_depth"
 */
function _camelToSnake(name) {
    const result = [];
    for (let i = 0; i < name.length; i++) {
        const ch = name[i];
        if (ch >= 'A' && ch <= 'Z') {
            result.push('_');
            result.push(ch.toLowerCase());
        } else {
            result.push(ch);
        }
    }
    return result.join('');
}

/**
 * Convert snake_case to camelCase.
 * E.g. "shadow_depth" → "shadowDepth"
 */
function _snakeToCamel(name) {
    const parts = name.split('_');
    let result = parts[0];
    for (let i = 1; i < parts.length; i++) {
        result += parts[i].charAt(0).toUpperCase() + parts[i].slice(1);
    }
    return result;
}

/**
 * Check whether text contains any operator that can carry spacing bits.
 * Longer operators are checked first so that "==" is not mistaken for "=".
 */
function _hasOperators(text) {
    for (let i = 0; i < _SPACED_OPERATORS.length; i++) {
        if (text.includes(_SPACED_OPERATORS[i])) {
            return true;
        }
    }
    return false;
}

/**
 * Adjust spacing around every recognised operator in text.
 * If useSpaces is true, ensure spaces surround each operator.
 * If useSpaces is false, remove surrounding spaces.
 */
function _applyOperatorSpacing(text, useSpaces) {
    for (let i = 0; i < _SPACED_OPERATORS.length; i++) {
        const op = _SPACED_OPERATORS[i];
        if (!text.includes(op)) continue;
        const escapedOp = _escapeRegex(op);
        if (useSpaces) {
            text = text.replace(new RegExp('\\s*' + escapedOp + '\\s*', 'g'), ' ' + op + ' ');
        } else {
            text = text.replace(new RegExp('\\s*' + escapedOp + '\\s*', 'g'), op);
        }
    }
    return text;
}

/**
 * Apply variable-name remapping to a raw line.
 * Replaces all occurrences of original names with their encoded equivalents,
 * using word-boundary matching to avoid partial replacements.
 */
function _applyVarMap(raw, varMap) {
    const keys = Object.keys(varMap);
    for (let k = 0; k < keys.length; k++) {
        const orig = keys[k];
        const encoded = varMap[orig];
        const regex = new RegExp('\\b' + _escapeRegex(orig) + '\\b', 'g');
        raw = raw.replace(regex, encoded);
    }
    return raw;
}

// ============================================================================
// 4. CODE-LINE GENERATION FUNCTIONS
// ============================================================================

/**
 * Channel 0 helper: consume up to 2 bits from trailing-whitespace bits
 * and return the whitespace count (0–3) plus the updated index.
 */
function _consumeTW(twBits, twIdx) {
    let tw = 0;
    let consumed = 0;
    if (twIdx + 1 < twBits.length) {
        tw = (twBits[twIdx] << 1) | twBits[twIdx + 1];
        consumed = 2;
    } else if (twIdx < twBits.length) {
        tw = twBits[twIdx] << 1;
        consumed = 1;
    }
    return { tw: tw, twIdx: twIdx + consumed };
}

/**
 * Generate a comment line with optional steganographic encoding
 * (channels 0 and 5).
 * Returns { line, twIdx, ciIdx }.
 */
function _generateComment(ld, codeType, twBits, twIdx, ciBits, ciIdx, varMap) {
    const indent = ld.indent || 0;
    const text = ld.text;

    // Channel 5: comment indentation (1 bit)
    let extraIndent = 0;
    if (ciIdx < ciBits.length) {
        if (ciBits[ciIdx]) {
            extraIndent = 4;
        }
        ciIdx += 1;
    }

    // Channel 0: trailing whitespace (2 bits)
    const twResult = _consumeTW(twBits, twIdx);
    twIdx = twResult.twIdx;
    const tw = twResult.tw;

    const prefix = (codeType === 'python') ? '#' : '//';
    let raw = ' '.repeat(indent + extraIndent) + prefix + ' ' + text;

    raw = _applyVarMap(raw, varMap);

    const line = raw + ' '.repeat(tw);
    return { line: line, twIdx: twIdx, ciIdx: ciIdx };
}

/**
 * Generate a function-definition line (channel 0).
 * Returns { line, twIdx }.
 */
function _generateFunctionDef(ld, codeType, twBits, twIdx, varMap) {
    const indent = ld.indent || 0;
    const name = ld.name;
    const params = ld.params || '';

    const twResult = _consumeTW(twBits, twIdx);
    twIdx = twResult.twIdx;
    const tw = twResult.tw;

    let raw;
    if (codeType === 'python') {
        raw = ' '.repeat(indent) + 'def ' + name + '(' + params + '):';
    } else {
        raw = ' '.repeat(indent) + 'function ' + name + '(' + params + ') {';
    }

    raw = _applyVarMap(raw, varMap);

    const line = raw + ' '.repeat(tw);
    return { line: line, twIdx: twIdx };
}

/**
 * Generate an assignment line (channels 0, 1, 2).
 * Returns { line, twIdx, vcIdx, opIdx }.
 */
function _generateAssign(ld, codeType, twBits, twIdx, vcBits, vcIdx, opBits, opIdx, varMap) {
    const indent = ld.indent || 0;
    let varName = ld.var;
    const value = ld.value;
    const originalVar = varName;

    // Channel 1: variable case (1 bit)
    if (vcIdx < vcBits.length && _isMultiWord(varName)) {
        if (vcBits[vcIdx]) {
            varName = _camelToSnake(varName);
            varMap[originalVar] = varName;
        } else {
            varMap[originalVar] = varName;
        }
        vcIdx += 1;
    } else {
        varMap[originalVar] = varName;
    }

    // Channel 2: operator spacing (1 bit)
    // bit 0 → spaces, bit 1 → no spaces
    let useSpaces = true;
    if (opIdx < opBits.length) {
        useSpaces = !Boolean(opBits[opIdx]);
        opIdx += 1;
    }

    // Channel 0: trailing whitespace (2 bits)
    const twResult = _consumeTW(twBits, twIdx);
    twIdx = twResult.twIdx;
    const tw = twResult.tw;

    const opStr = useSpaces ? ' = ' : '=';
    let raw;
    if (codeType === 'python') {
        raw = ' '.repeat(indent) + varName + opStr + value;
    } else {
        raw = ' '.repeat(indent) + 'let ' + varName + opStr + value + ';';
    }

    raw = _applyVarMap(raw, varMap);

    const line = raw + ' '.repeat(tw);
    return { line: line, twIdx: twIdx, vcIdx: vcIdx, opIdx: opIdx };
}

/**
 * Generate a string-assignment line (channels 0, 1, 2, 4).
 * Returns { line, twIdx, vcIdx, opIdx, qsIdx }.
 */
function _generateStringAssign(ld, codeType, twBits, twIdx, vcBits, vcIdx, opBits, opIdx, qsBits, qsIdx, varMap) {
    const indent = ld.indent || 0;
    let varName = ld.var;
    const value = ld.value;
    const originalVar = varName;

    // Channel 1: variable case (1 bit)
    if (vcIdx < vcBits.length && _isMultiWord(varName)) {
        if (vcBits[vcIdx]) {
            varName = _camelToSnake(varName);
            varMap[originalVar] = varName;
        } else {
            varMap[originalVar] = varName;
        }
        vcIdx += 1;
    } else {
        varMap[originalVar] = varName;
    }

    // Channel 2: operator spacing (1 bit)
    let useSpaces = true;
    if (opIdx < opBits.length) {
        useSpaces = !Boolean(opBits[opIdx]);
        opIdx += 1;
    }

    // Channel 4: quote style (1 bit)
    let quote = "'";
    if (qsIdx < qsBits.length) {
        if (qsBits[qsIdx]) {
            quote = '"';
        }
        qsIdx += 1;
    }

    // Channel 0: trailing whitespace (2 bits)
    const twResult = _consumeTW(twBits, twIdx);
    twIdx = twResult.twIdx;
    const tw = twResult.tw;

    const opStr = useSpaces ? ' = ' : '=';
    let raw;
    if (codeType === 'python') {
        raw = ' '.repeat(indent) + varName + opStr + quote + value + quote;
    } else {
        raw = ' '.repeat(indent) + 'let ' + varName + opStr + quote + value + quote + ';';
    }

    raw = _applyVarMap(raw, varMap);

    const line = raw + ' '.repeat(tw);
    return { line: line, twIdx: twIdx, vcIdx: vcIdx, opIdx: opIdx, qsIdx: qsIdx };
}

/**
 * Generate a control-flow line (while, if, elif, else, for).
 * Uses channels 0 and 2.
 * Returns { line, twIdx, opIdx }.
 */
function _generateControlFlow(ld, codeType, twBits, twIdx, opBits, opIdx, varMap) {
    const indent = ld.indent || 0;
    const ltype = ld.type;
    const condition = ld.condition || '';
    const iterTarget = ld.iter_target || '';
    const rangeDef = ld.range || '';

    // Channel 2: operator spacing (1 bit)
    let useSpaces = true;
    const hasOp = _hasOperators(condition);
    if (hasOp && opIdx < opBits.length) {
        useSpaces = !Boolean(opBits[opIdx]);
        opIdx += 1;
    }

    // Channel 0: trailing whitespace (2 bits)
    const twResult = _consumeTW(twBits, twIdx);
    twIdx = twResult.twIdx;
    const tw = twResult.tw;

    let raw;
    if (ltype === 'while') {
        const cond = hasOp ? _applyOperatorSpacing(condition, useSpaces) : condition;
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'while ' + cond + ':';
        } else {
            raw = ' '.repeat(indent) + 'while (' + cond + ') {';
        }
    } else if (ltype === 'if') {
        const cond = hasOp ? _applyOperatorSpacing(condition, useSpaces) : condition;
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'if ' + cond + ':';
        } else {
            raw = ' '.repeat(indent) + 'if (' + cond + ') {';
        }
    } else if (ltype === 'elif') {
        const cond = hasOp ? _applyOperatorSpacing(condition, useSpaces) : condition;
        raw = ' '.repeat(indent) + 'elif ' + cond + ':';
    } else if (ltype === 'else') {
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'else:';
        } else {
            raw = ' '.repeat(indent) + '} else {';
        }
    } else if (ltype === 'for') {
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'for ' + iterTarget + ' in ' + rangeDef + ':';
        } else {
            raw = ' '.repeat(indent) + 'for (let ' + iterTarget + ' = 0; ' + iterTarget + ' < ' + rangeDef + '; ' + iterTarget + '++) {';
        }
    } else {
        raw = '';
    }

    raw = _applyVarMap(raw, varMap);

    const line = raw + ' '.repeat(tw);
    return { line: line, twIdx: twIdx, opIdx: opIdx };
}

/**
 * Generate blank line(s) — channel 3 only.
 * Returns { blankLines, blIdx }.
 *   blankLines is a string: "" for 1 blank line, "\n" for 2 blank lines.
 *   (The caller's join(\"\\n\") adds a separator newline, completing the count.)
 */
function _generateBlank(ld, blBits, blIdx) {
    let count = 1;
    if (blIdx < blBits.length) {
        count = (blBits[blIdx] === 0) ? 1 : 2;
        blIdx += 1;
    }
    return { blankLines: '\n'.repeat(count - 1), blIdx: blIdx };
}

/**
 * Generate a simple line: return, call, import, class_def (channel 0).
 * Returns { line, twIdx }.
 */
function _generateSimple(ld, codeType, twBits, twIdx, varMap) {
    const indent = ld.indent || 0;
    const ltype = ld.type;

    const twResult = _consumeTW(twBits, twIdx);
    twIdx = twResult.twIdx;
    const tw = twResult.tw;

    let raw;
    if (ltype === 'return_stmt') {
        const val = ld.value || '';
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'return ' + val;
        } else {
            raw = ' '.repeat(indent) + 'return ' + val + ';';
        }
    } else if (ltype === 'call') {
        const func = ld.func;
        const args = ld.args || '';
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + func + '(' + args + ')';
        } else {
            raw = ' '.repeat(indent) + func + '(' + args + ');';
        }
    } else if (ltype === 'import') {
        const mod = ld.module;
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'import ' + mod;
        } else {
            raw = ' '.repeat(indent) + 'const ' + mod + " = require('" + mod + "');";
        }
    } else if (ltype === 'class_def') {
        const name = ld.name;
        if (codeType === 'python') {
            raw = ' '.repeat(indent) + 'class ' + name + ':';
        } else {
            raw = ' '.repeat(indent) + 'class ' + name + ' {';
        }
    } else {
        raw = '';
    }

    raw = _applyVarMap(raw, varMap);

    const line = raw + ' '.repeat(tw);
    return { line: line, twIdx: twIdx };
}

const CHANNEL_COUNT = 6;

/**
 * Count how many bits each channel can accommodate for the given code_lines.
 * Returns an array of 6 integers.
 */
function _countChannelCapacity(codeLines) {
    const caps = [0, 0, 0, 0, 0, 0];

    for (let i = 0; i < codeLines.length; i++) {
        const ld = codeLines[i];
        const lt = ld.type;

        // Channel 0: every non-blank line contributes 2 bits.
        if (lt !== 'blank') {
            caps[0] += 2;
        }

        // Channel 1: multi-word assign / string_assign lines.
        if ((lt === 'assign' || lt === 'string_assign') && _isMultiWord(ld.var || '')) {
            caps[1] += 1;
        }

        // Channel 2: lines that contain operators.
        if (lt === 'assign' || lt === 'string_assign') {
            caps[2] += 1;
        } else if ((lt === 'if' || lt === 'elif' || lt === 'while') && _hasOperators(ld.condition || '')) {
            caps[2] += 1;
        }

        // Channel 3: blank lines.
        if (lt === 'blank') {
            caps[3] += 1;
        }

        // Channel 4: string_assign lines.
        if (lt === 'string_assign') {
            caps[4] += 1;
        }

        // Channel 5: comment lines.
        if (lt === 'comment') {
            caps[5] += 1;
        }
    }

    return caps;
}

/**
 * Return the total bit capacity of a template.
 */
function getTemplateCapacity(template) {
    const caps = _countChannelCapacity(template.code_lines);
    let total = 0;
    for (let i = 0; i < caps.length; i++) {
        total += caps[i];
    }
    // The total must accommodate: 16 (length) + msgBytes*8 + 16 (CRC)
    return total;
}

/**
 * Return the maximum message byte length that can fit in a template.
 */
function getMaxMessageBytes(template) {
    const totalBits = getTemplateCapacity(template);
    if (totalBits < 32) return 0;
    return Math.floor((totalBits - 32) / 8);
}

// ============================================================================
// 5. ENCODING ENGINE
// ============================================================================

/**
 * Encode a secret message into a code poem.
 *
 * Builds a packet [length(2B BE)] + message(UTF-8) + CRC16(2B BE),
 * converts it to a bit-stream, and distributes the bits across six
 * steganographic channels in round-robin order, then walks the template's
 * code_lines to generate the encoded output.
 *
 * @param {string} message - The secret message to hide.
 * @param {object} poemTemplate - Template object with `code_lines` array.
 * @param {string} codeType - "python" or "javascript".
 * @returns {string} The complete code poem as a string.
 */
function encode(message, poemTemplate, codeType) {
    if (codeType === undefined) {
        codeType = 'python';
    }
    const codeLines = poemTemplate.code_lines;

    // ---- 1. Build the packet ----
    const msgBytes = encodeUTF8(message);
    const lengthPrefix = new Uint8Array(2);
    lengthPrefix[0] = (msgBytes.length >> 8) & 0xFF;
    lengthPrefix[1] = msgBytes.length & 0xFF;
    const crcVal = crc16(msgBytes);
    const crcBytes = new Uint8Array(2);
    crcBytes[0] = (crcVal >> 8) & 0xFF;
    crcBytes[1] = crcVal & 0xFF;

    // Concatenate: length + message + CRC
    const packet = new Uint8Array(2 + msgBytes.length + 2);
    packet.set(lengthPrefix, 0);
    packet.set(msgBytes, 2);
    packet.set(crcBytes, 2 + msgBytes.length);

    // ---- 2. Convert to bit-stream ----
    const allBits = bytesToBits(packet);

    // ---- 3. Distribute across channels in round-robin fashion ----
    const channelBits = [[], [], [], [], [], []];
    for (let i = 0; i < allBits.length; i++) {
        channelBits[i % CHANNEL_COUNT].push(allBits[i]);
    }

    const twBits = channelBits[0];
    const vcBits = channelBits[1];
    const opBits = channelBits[2];
    const blBits = channelBits[3];
    const qsBits = channelBits[4];
    const ciBits = channelBits[5];

    // ---- 4. Walk code_lines and generate output ----
    let twIdx = 0, vcIdx = 0, opIdx = 0, blIdx = 0, qsIdx = 0, ciIdx = 0;
    const varMap = {};
    const outputLines = [];

    for (let i = 0; i < codeLines.length; i++) {
        const ld = codeLines[i];
        const lt = ld.type;

        if (lt === 'comment') {
            const result = _generateComment(ld, codeType, twBits, twIdx, ciBits, ciIdx, varMap);
            twIdx = result.twIdx;
            ciIdx = result.ciIdx;
            outputLines.push(result.line);
        } else if (lt === 'function_def') {
            const result = _generateFunctionDef(ld, codeType, twBits, twIdx, varMap);
            twIdx = result.twIdx;
            outputLines.push(result.line);
        } else if (lt === 'assign') {
            const result = _generateAssign(ld, codeType, twBits, twIdx, vcBits, vcIdx, opBits, opIdx, varMap);
            twIdx = result.twIdx;
            vcIdx = result.vcIdx;
            opIdx = result.opIdx;
            outputLines.push(result.line);
        } else if (lt === 'string_assign') {
            const result = _generateStringAssign(ld, codeType, twBits, twIdx, vcBits, vcIdx, opBits, opIdx, qsBits, qsIdx, varMap);
            twIdx = result.twIdx;
            vcIdx = result.vcIdx;
            opIdx = result.opIdx;
            qsIdx = result.qsIdx;
            outputLines.push(result.line);
        } else if (lt === 'while' || lt === 'if' || lt === 'elif' || lt === 'else' || lt === 'for') {
            const result = _generateControlFlow(ld, codeType, twBits, twIdx, opBits, opIdx, varMap);
            twIdx = result.twIdx;
            opIdx = result.opIdx;
            outputLines.push(result.line);
        } else if (lt === 'blank') {
            const result = _generateBlank(ld, blBits, blIdx);
            blIdx = result.blIdx;
            outputLines.push(result.blankLines);
        } else if (lt === 'return_stmt' || lt === 'call' || lt === 'import' || lt === 'class_def') {
            const result = _generateSimple(ld, codeType, twBits, twIdx, varMap);
            twIdx = result.twIdx;
            outputLines.push(result.line);
        } else {
            outputLines.push('');
        }
    }

    // ---- 5. Join with newlines ----
    return outputLines.join('\n');
}

// ============================================================================
// 6. DECODING ENGINE
// ============================================================================

/**
 * Operators checked for spacing steganography, in the decoder's search order.
 * Matches Python decoder._OPERATORS exactly.
 */
const _OPERATORS_DECODE = ["==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "<", ">", "="];

/**
 * Extract 2 bits from trailing whitespace of a line.
 * Returns [bit0, bit1] where each is 0 or 1.
 * 0 spaces = 00, 1 space = 01, 2 spaces = 10, 3 spaces = 11 (clamped).
 */
function _extractTrailingWS(line) {
    // Count trailing spaces without using regex on full line
    let count = 0;
    for (let i = line.length - 1; i >= 0; i--) {
        if (line[i] === ' ') {
            count++;
        } else {
            break;
        }
    }
    count = Math.min(count, 3);
    return [(count >> 1) & 1, count & 1];
}

/**
 * Extract 1 bit from variable name case in an assignment line.
 * Returns 0 for camelCase, 1 for snake_case, or null if not a recognisable
 * assignment.  Handles both Python (varName = ...) and JavaScript
 * (let varName = ...) formats.
 */
function _extractVariableCase(line) {
    // Try JavaScript pattern first: let/const/var varname =
    let m = line.match(/^\s*(?:let|const|var)\s+([a-zA-Z_]\w*)\s*=/);
    if (!m) {
        // Try Python pattern: varname =
        m = line.match(/^\s*([a-zA-Z_]\w*)\s*=/);
    }
    if (!m) {
        return null;
    }
    const varName = m[1];
    return _isCamelCase(varName) ? 0 : 1;
}

/**
 * Extract 1 bit from operator spacing.
 * Finds the first recognised operator and checks whether it is surrounded
 * by spaces. Returns 0 (spaces on both sides) or 1 (otherwise), or null
 * if no operator is found.
 */
function _extractOperatorSpacing(line) {
    for (let i = 0; i < _OPERATORS_DECODE.length; i++) {
        const op = _OPERATORS_DECODE[i];
        if (line.indexOf(op) === -1) continue;
        const m = line.match(new RegExp('(\\s*)' + _escapeRegex(op) + '(\\s*)'));
        if (m) {
            const before = m[1];
            const after = m[2];
            return (before && after) ? 0 : 1;
        }
    }
    return null;
}

/**
 * Extract 1 bit from quote style in string assignments.
 * Returns 0 (single quotes) or 1 (double quotes), or null if no match.
 */
function _extractQuoteStyle(line) {
    const m = line.match(/=\s*(['"])(?:[^'\\]|\\.)*\1/);
    if (!m) return null;
    return m[1] === "'" ? 0 : 1;
}

/**
 * Extract 1 bit from comment indentation.
 * Returns 0 if at baseLevel, 1 if at baseLevel+4, null otherwise.
 */
function _extractCommentIndent(line, baseLevel) {
    const m = line.match(/^(\s*)(?:#|\/\/)/);
    if (!m) return null;
    const indent = m[1].length;
    if (indent === baseLevel) return 0;
    if (indent === baseLevel + 4) return 1;
    return null;
}

/**
 * Determine the base indentation level for comments.
 * The minimum indentation level across all comment lines is taken
 * as the base level (encodes bit 0).
 */
function _findCommentBaseIndent(lines) {
    const levels = new Set();
    for (let i = 0; i < lines.length; i++) {
        const m = lines[i].match(/^(\s*)(?:#|\/\/)/);
        if (m) {
            levels.add(m[1].length);
        }
    }
    if (levels.size === 0) return 0;
    return Math.min.apply(null, Array.from(levels));
}

/**
 * Extract bits from blank-line runs between code blocks.
 * A run of 1 blank line encodes 0; a run of 2 encodes 1.
 * Runs longer than 2 are treated as multiple slots.
 */
function _extractBlankLines(lines) {
    const bits = [];
    let i = 0;
    while (i < lines.length) {
        if (lines[i].trim() === '') {
            const runStart = i;
            while (i < lines.length && lines[i].trim() === '') {
                i++;
            }
            let runLen = i - runStart;
            // Each encoding slot consumes 1 or 2 blank lines
            while (runLen >= 2) {
                bits.push(1);
                runLen -= 2;
            }
            if (runLen === 1) {
                bits.push(0);
            }
        } else {
            i++;
        }
    }
    return bits;
}

/**
 * Interleave bits from six channels in round-robin order.
 * Channels that have been exhausted are skipped.
 */
function _interleaveRoundRobin(channelBits) {
    const result = [];
    let maxLen = 0;
    for (let i = 0; i < channelBits.length; i++) {
        if (channelBits[i].length > maxLen) {
            maxLen = channelBits[i].length;
        }
    }
    for (let roundIdx = 0; roundIdx < maxLen; roundIdx++) {
        for (let chIdx = 0; chIdx < 6; chIdx++) {
            if (roundIdx < channelBits[chIdx].length) {
                result.push(channelBits[chIdx][roundIdx]);
            }
        }
    }
    return result;
}

/**
 * Extract a hidden message from a code poem.
 *
 * Parses the code, extracts bits from all six steganographic channels,
 * reconstructs the original bit-stream via round-robin interleaving, and
 * verifies the CRC-16 checksum.
 *
 * @param {string} code - The complete code-poem string.
 * @returns {string} The original hidden message.
 * @throws {Error} If no valid message is found or the CRC-16 check fails.
 */
function decode(code) {
    const lines = code.split('\n');

    // ---- Determine comment base-indent level ----
    const commentBase = _findCommentBaseIndent(lines);

    // ---- Extract bits from each channel ----
    const twBits = [];  // channel 0: trailing whitespace
    const vcBits = [];  // channel 1: variable naming case
    const opBits = [];  // channel 2: operator spacing
    const qsBits = [];  // channel 4: quote style
    const ciBits = [];  // channel 5: comment indentation

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];

        if (line.trim() === '') {
            // Blank line -- handled separately (channel 3).
            continue;
        }

        // Channel 0: trailing whitespace (every non-blank line)
        const [b0, b1] = _extractTrailingWS(line);
        twBits.push(b0);
        twBits.push(b1);

        // Channel 1: variable case
        const vcBit = _extractVariableCase(line);
        if (vcBit !== null) {
            vcBits.push(vcBit);
        }

        // Channel 2: operator spacing
        const opBit = _extractOperatorSpacing(line);
        if (opBit !== null) {
            opBits.push(opBit);
        }

        // Channel 4: quote style
        const qsBit = _extractQuoteStyle(line);
        if (qsBit !== null) {
            qsBits.push(qsBit);
        }

        // Channel 5: comment indentation
        const ciBit = _extractCommentIndent(line, commentBase);
        if (ciBit !== null) {
            ciBits.push(ciBit);
        }
    }

    // Channel 3: blank lines
    const blBits = _extractBlankLines(lines);

    const channelBits = [twBits, vcBits, opBits, blBits, qsBits, ciBits];

    // ---- Interleave bits back into original stream ----
    const allBits = _interleaveRoundRobin(channelBits);

    if (allBits.length < 32) {
        throw new Error(
            'Insufficient data: found only ' + allBits.length + ' bits, ' +
            'need at least 32 (16-bit length + 16-bit CRC).'
        );
    }

    // ---- Parse packet ----
    // First 16 bits -> message length
    const lengthBits = allBits.slice(0, 16);
    const msgLen = bitsToInt(lengthBits);

    // Next msgLen*8 bits -> message
    const msgStart = 16;
    const msgEnd = msgStart + msgLen * 8;
    if (msgEnd > allBits.length) {
        throw new Error(
            'Truncated packet: expected ' + msgLen + ' message bytes + CRC, ' +
            'but only ' + (allBits.length - 16) + ' bits remain.'
        );
    }
    const msgBits = allBits.slice(msgStart, msgEnd);

    // Next 16 bits -> CRC
    const crcStart = msgEnd;
    const crcEnd = crcStart + 16;
    if (crcEnd > allBits.length) {
        throw new Error('Truncated packet: missing CRC-16 checksum.');
    }
    const crcBitsRecovered = allBits.slice(crcStart, crcEnd);
    const expectedCRC = bitsToInt(crcBitsRecovered);

    // ---- Convert & verify ----
    const msgBytes = bitsToBytes(msgBits);

    const computedCRC = crc16(msgBytes);
    if (computedCRC !== expectedCRC) {
        throw new Error(
            'CRC-16 mismatch: expected 0x' + expectedCRC.toString(16).toUpperCase().padStart(4, '0') + ', ' +
            'computed 0x' + computedCRC.toString(16).toUpperCase().padStart(4, '0') + '. ' +
            'Data may be corrupted.'
        );
    }

    // Decode UTF-8
    let message;
    try {
        message = decodeUTF8(msgBytes);
    } catch (exc) {
        throw new Error('Invalid UTF-8 in decoded message: ' + exc.message);
    }

    return message;
}

// ============================================================================
// 7. SYNTAX HIGHLIGHTING
// ============================================================================

/**
 * Simple syntax highlighting for Python and JavaScript code.
 * Wraps keywords, strings, comments, numbers, and function names
 * in <span> elements with CSS classes (syn-keyword, syn-string,
 * syn-comment, syn-number, syn-func).
 *
 * @param {string} code - Raw code string.
 * @param {string} codeType - "python" or "javascript".
 * @returns {string} HTML string with highlighting spans.
 */
function _highlightCode(code, codeType) {
    // Escape HTML entities first
    let html = code
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

    // Order matters: strings and comments first to avoid highlighting
    // keywords/numbers inside them.

    if (codeType === 'python') {
        // Python strings: single-quoted, double-quoted, triple-quoted
        html = html.replace(/(f?r?'''[\s\S]*?'''|f?r?"""[\s\S]*?"""|f?r?'(?:[^'\\]|\\.)*'|f?r?"(?:[^"\\]|\\.)*")/g,
            '<span class="syn-string">$1</span>');
        // Python comments: # to end of line
        html = html.replace(/(#[^\n]*)/g, '<span class="syn-comment">$1</span>');
        // Python keywords
        html = html.replace(/\b(def|class|import|from|return|if|elif|else|while|for|in|True|False|None|and|or|not|is|as|with|try|except|finally|raise|yield|lambda|pass|break|continue|global|nonlocal|assert|del)\b/g,
            '<span class="syn-keyword">$1</span>');
        // Numbers
        html = html.replace(/\b(\d+\.?\d*)\b/g, '<span class="syn-number">$1</span>');
        // Function definitions: def functionName
        html = html.replace(/\b(def\s+)([a-zA-Z_]\w*)/g,
            '$1<span class="syn-func">$2</span>');
    } else {
        // JavaScript comments: // to end of line, and /* ... */
        html = html.replace(/(\/\/[^\n]*)/g, '<span class="syn-comment">$1</span>');
        html = html.replace(/(\/\*[\s\S]*?\*\/)/g, '<span class="syn-comment">$1</span>');
        // JavaScript strings: single, double, template literals
        html = html.replace(/(`(?:[^`\\]|\\.)*`|'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")/g,
            '<span class="syn-string">$1</span>');
        // JavaScript keywords
        html = html.replace(/\b(function|class|const|let|var|return|if|else|while|for|do|switch|case|break|continue|new|this|typeof|instanceof|true|false|null|undefined|import|export|default|from|async|await|try|catch|finally|throw|of|in)\b/g,
            '<span class="syn-keyword">$1</span>');
        // Numbers
        html = html.replace(/\b(\d+\.?\d*)\b/g, '<span class="syn-number">$1</span>');
        // Function definitions: function functionName
        html = html.replace(/\b(function\s+)([a-zA-Z_]\w*)/g,
            '$1<span class="syn-func">$2</span>');
    }

    return html;
}

// ============================================================================
// 8. UI LOGIC
// ============================================================================

document.addEventListener('DOMContentLoaded', function () {

    // ---- DOM references ----
    const themeSelect = document.getElementById('themeSelect');
    const messageInput = document.getElementById('messageInput');
    const codeTypeSelect = document.getElementById('codeTypeSelect');
    const generateBtn = document.getElementById('generateBtn');
    const outputContainer = document.getElementById('outputContainer');
    const outputActions = document.getElementById('outputActions');
    const copyBtn = document.getElementById('copyBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    const extractToggle = document.getElementById('extractToggle');
    const extractContent = document.getElementById('extractContent');
    const extractInput = document.getElementById('extractInput');
    const extractBtn = document.getElementById('extractBtn');
    const extractStatus = document.getElementById('extractStatus');
    const extractResult = document.getElementById('extractResult');
    const extractMessage = document.getElementById('extractMessage');
    const statusArea = document.getElementById('statusArea');
    const toastContainer = document.getElementById('toastContainer');
    const themeToggleBtn = document.getElementById('themeToggle');
    const messageCounter = document.getElementById('messageCounter');

    // ---- Dark mode ----
    function getDarkMode() {
        const stored = localStorage.getItem('poetsteg-dark-mode');
        if (stored !== null) return stored === 'true';
        return window.matchMedia('(prefers-color-scheme: dark)').matches;
    }

    function applyDarkMode(dark) {
        document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    }

    const isDark = getDarkMode();
    applyDarkMode(isDark);

    themeToggleBtn.addEventListener('click', function () {
        const current = document.documentElement.getAttribute('data-theme') === 'dark';
        const next = !current;
        applyDarkMode(next);
        localStorage.setItem('poetsteg-dark-mode', next.toString());
    });

    // ---- Populate theme selector ----
    function populateThemeSelect() {
        const themes = Object.keys(POEM_TEMPLATES);
        themeSelect.innerHTML = '';
        for (let i = 0; i < themes.length; i++) {
            const theme = themes[i];
            const tpl = POEM_TEMPLATES[theme];
            const option = document.createElement('option');
            option.value = theme;
            // Display name from template title
            const titleParts = tpl.title.split(' / ');
            option.textContent = titleParts[0];
            themeSelect.appendChild(option);
        }
        // Set first theme as default
        if (themes.length > 0) {
            themeSelect.value = themes[0];
        }
    }
    populateThemeSelect();

    // ---- Message counter ----
    function updateMessageCounter() {
        const text = messageInput.value;
        const bytes = encodeUTF8(text).length;
        const selectedTheme = themeSelect.value;
        let maxBytes = 0;
        if (selectedTheme && POEM_TEMPLATES[selectedTheme]) {
            maxBytes = getMaxMessageBytes(POEM_TEMPLATES[selectedTheme]);
        }
        messageCounter.textContent = text.length + ' 字符 / ' + bytes + ' 字节' +
            (maxBytes > 0 ? ' (容量: ' + maxBytes + ' 字节)' : '');
    }

    messageInput.addEventListener('input', updateMessageCounter);
    themeSelect.addEventListener('change', updateMessageCounter);
    updateMessageCounter();

    // ---- Toast system ----
    function showToast(msg, type) {
        const toast = document.createElement('div');
        toast.className = 'toast';
        if (type === 'error') {
            toast.style.background = 'var(--error)';
            toast.style.color = '#fff';
        } else if (type === 'success') {
            toast.style.background = 'var(--success)';
            toast.style.color = '#fff';
        }
        toast.textContent = msg;
        toastContainer.appendChild(toast);

        // Auto-remove after animation (~2.15s matches CSS timing)
        setTimeout(function () {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 2150);
    }

    // ---- Status messages ----
    function showStatus(el, msg, type) {
        el.textContent = msg;
        el.className = 'status-area status-' + type;
    }

    function clearStatus(el) {
        el.textContent = '';
        el.className = 'status-area';
    }

    // ---- Set loading state ----
    function setLoading(btn, loading) {
        if (loading) {
            btn.classList.add('is-loading');
            btn.disabled = true;
        } else {
            btn.classList.remove('is-loading');
            btn.disabled = false;
        }
    }

    // ---- Render generated code ----
    function renderOutput(code, codeType) {
        const lines = code.split('\n');
        const highlighted = _highlightCode(code, codeType);

        // Build line-by-line with line numbers
        let html = '<div class="code-display">';
        const highlightedLines = highlighted.split('\n');
        for (let i = 0; i < lines.length; i++) {
            html += '<div class="code-line">';
            html += '<span class="code-line-number">' + (i + 1) + '</span>';
            html += '<span class="code-line-content">' + (highlightedLines[i] || '') + '</span>';
            html += '</div>';
        }
        html += '</div>';

        outputContainer.innerHTML = html;
        outputActions.style.display = 'flex';
    }

    // ---- Generate button ----
    generateBtn.addEventListener('click', function () {
        clearStatus(statusArea);

        const message = messageInput.value.trim();
        if (!message) {
            showStatus(statusArea, '请输入要隐藏的信息。', 'error');
            return;
        }

        const selectedTheme = themeSelect.value;
        if (!selectedTheme || !POEM_TEMPLATES[selectedTheme]) {
            showStatus(statusArea, '请选择有效的诗歌主题。', 'error');
            return;
        }

        const codeType = codeTypeSelect.value;
        const template = POEM_TEMPLATES[selectedTheme];

        // Check capacity
        const maxBytes = getMaxMessageBytes(template);
        const msgBytes = encodeUTF8(message);
        if (msgBytes.length > maxBytes) {
            showStatus(statusArea,
                '信息过长！当前主题最大容量为 ' + maxBytes + ' 字节，' +
                '你的信息为 ' + msgBytes.length + ' 字节。请缩短信息或更换主题。',
                'error');
            return;
        }

        setLoading(generateBtn, true);

        // Use setTimeout to allow the loading state to render before encode
        setTimeout(function () {
            try {
                const poem = encode(message, template, codeType);
                renderOutput(poem, codeType);
                showStatus(statusArea, '代码诗歌生成成功！共生成 ' + (poem.split('\n').length) + ' 行。', 'success');

                // Pre-fill extract input
                extractInput.value = poem;
            } catch (err) {
                showStatus(statusArea, '编码失败：' + err.message, 'error');
                console.error(err);
            }
            setLoading(generateBtn, false);
        }, 50);
    });

    // ---- Copy button ----
    copyBtn.addEventListener('click', function () {
        const codeDisplay = outputContainer.querySelector('.code-display');
        if (!codeDisplay) return;

        // Extract raw text (without HTML/syntax highlighting)
        // We need the pre-highlighting text. Let's reconstruct from line content.
        const lineContents = outputContainer.querySelectorAll('.code-line-content');
        if (!lineContents || lineContents.length === 0) return;

        const lines = [];
        for (let i = 0; i < lineContents.length; i++) {
            // Get text content without HTML tags
            lines.push(lineContents[i].textContent);
        }
        const rawCode = lines.join('\n');

        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(rawCode).then(function () {
                showToast('已复制到剪贴板！', 'success');
            }).catch(function () {
                fallbackCopy(rawCode);
            });
        } else {
            fallbackCopy(rawCode);
        }
    });

    function fallbackCopy(text) {
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.left = '-9999px';
        textarea.style.top = '-9999px';
        document.body.appendChild(textarea);
        textarea.focus();
        textarea.select();
        try {
            document.execCommand('copy');
            showToast('已复制到剪贴板！', 'success');
        } catch (e) {
            showToast('复制失败，请手动复制。', 'error');
        }
        document.body.removeChild(textarea);
    }

    // ---- Download button ----
    downloadBtn.addEventListener('click', function () {
        const lineContents = outputContainer.querySelectorAll('.code-line-content');
        if (!lineContents || lineContents.length === 0) return;

        const lines = [];
        for (let i = 0; i < lineContents.length; i++) {
            lines.push(lineContents[i].textContent);
        }
        const rawCode = lines.join('\n');

        const codeType = codeTypeSelect.value;
        const ext = (codeType === 'python') ? 'py' : 'js';
        const mimeType = (codeType === 'python') ? 'text/x-python' : 'text/javascript';
        const filename = 'poem.' + ext;

        const blob = new Blob([rawCode], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showToast('文件已下载：' + filename, 'success');
    });

    // ---- Extract toggle ----
    extractToggle.addEventListener('click', function () {
        const expanded = extractToggle.getAttribute('aria-expanded') === 'true';
        extractToggle.setAttribute('aria-expanded', (!expanded).toString());
        extractContent.hidden = expanded;
    });

    // ---- Extract button ----
    extractBtn.addEventListener('click', function () {
        clearStatus(extractStatus);
        extractResult.style.display = 'none';
        extractMessage.textContent = '';

        const code = extractInput.value.trim();
        if (!code) {
            showStatus(extractStatus, '请粘贴要提取的代码诗歌。', 'error');
            return;
        }

        setLoading(extractBtn, true);

        setTimeout(function () {
            try {
                const message = decode(code);
                extractMessage.textContent = message;
                extractResult.style.display = 'block';
                showStatus(extractStatus, '提取成功！', 'success');
            } catch (err) {
                showStatus(extractStatus, '提取失败：' + err.message, 'error');
                console.error(err);
            }
            setLoading(extractBtn, false);
        }, 50);
    });

}); // end DOMContentLoaded
