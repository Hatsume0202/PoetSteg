"""Pre-built code-poem templates for PoetSteg.

Each template produces valid, runnable Python code whose comments read
like a modern poem.  Variable and function names reinforce the imagery.

Ten themes are included: moonlight, ocean, code, silence, time,
starlight, memory, dream, city, freedom.
"""

from typing import Dict, List

from .encoder import encode

# ======================================================================
# 1. MOONLIGHT
# ======================================================================

MOONLIGHT_TEMPLATE: Dict = {
    "theme": "moonlight",
    "title": "Moonlight Algorithm / 月光算法",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "moonlight spills across the keyboard", "indent": 0},
        {"type": "comment", "text": "like a silent, weightless snow", "indent": 0},
        {"type": "function_def", "name": "moonlightAlgorithm", "params": "", "indent": 0},
        {"type": "comment", "text": "it covers every silence", "indent": 4},
        {"type": "assign", "var": "isQuiet", "value": "True", "indent": 4},
        {"type": "assign", "var": "shadowDepth", "value": "0", "indent": 4},
        {"type": "assign", "var": "echoCount", "value": "0", "indent": 4},
        {"type": "comment", "text": "while I am waiting here", "indent": 4},
        {"type": "while", "condition": "isQuiet", "indent": 4},
        {"type": "comment", "text": "time is a perfect circle", "indent": 8},
        {"type": "assign", "var": "echoCount", "value": "echoCount + 1", "indent": 8},
        {"type": "if", "condition": "echoCount > 3", "indent": 8},
        {"type": "assign", "var": "isQuiet", "value": "False", "indent": 12},
        {"type": "comment", "text": "shattered on the enter key", "indent": 12},
        {"type": "string_assign", "var": "moonWhisper", "value": "sleep", "indent": 4},
        {"type": "string_assign", "var": "secretWord", "value": "dream", "indent": 4},
        {"type": "return_stmt", "value": "shadowDepth", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "the one who calls the moonlight", "indent": 0},
        {"type": "comment", "text": "does not know they are the moonlight", "indent": 0},
        {"type": "assign", "var": "finalAnswer", "value": "moonlightAlgorithm()", "indent": 0},
        {"type": "assign", "var": "moonPhase", "value": "finalAnswer", "indent": 0},
        {"type": "comment", "text": "in the blinking cursor we completed", "indent": 0},
        {"type": "comment", "text": "one full and perfect breath", "indent": 0},
    ],
}

# ======================================================================
# 2. OCEAN
# ======================================================================

OCEAN_TEMPLATE: Dict = {
    "theme": "ocean",
    "title": "Deep Water Loop / 深海循环",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "the ocean remembers every shipwreck", "indent": 0},
        {"type": "comment", "text": "as a lullaby it hums at depth", "indent": 0},
        {"type": "function_def", "name": "oceanMemory", "params": "", "indent": 0},
        {"type": "comment", "text": "salt becomes the syntax of longing", "indent": 4},
        {"type": "assign", "var": "waveCount", "value": "0", "indent": 4},
        {"type": "assign", "var": "tideLevel", "value": "1", "indent": 4},
        {"type": "assign", "var": "lostSailor", "value": "0", "indent": 4},
        {"type": "comment", "text": "we dive into the unknown depth", "indent": 4},
        {"type": "for", "iter_target": "i", "range": "range(0, 7)", "indent": 4},
        {"type": "assign", "var": "waveCount", "value": "waveCount + tideLevel", "indent": 8},
        {"type": "if", "condition": "waveCount > 5", "indent": 8},
        {"type": "assign", "var": "tideLevel", "value": "tideLevel * 2", "indent": 12},
        {"type": "comment", "text": "the abyss stares back in binary", "indent": 8},
        {"type": "string_assign", "var": "oceanSaying", "value": "come home", "indent": 4},
        {"type": "string_assign", "var": "deepPromise", "value": "forever", "indent": 4},
        {"type": "return_stmt", "value": "lostSailor + waveCount", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "every tide is a function call", "indent": 0},
        {"type": "comment", "text": "returning what we never knew we sent", "indent": 0},
        {"type": "assign", "var": "shoreLine", "value": "oceanMemory()", "indent": 0},
        {"type": "assign", "var": "finalTide", "value": "shoreLine", "indent": 0},
        {"type": "comment", "text": "listen: the waves compile themselves", "indent": 0},
    ],
}

# ======================================================================
# 3. CODE
# ======================================================================

CODE_TEMPLATE: Dict = {
    "theme": "code",
    "title": "Source / 源代码",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "we are made of source code", "indent": 0},
        {"type": "comment", "text": "compiled from starlight and error messages", "indent": 0},
        {"type": "function_def", "name": "compileHeart", "params": "", "indent": 0},
        {"type": "comment", "text": "our syntax is borrowed from the void", "indent": 4},
        {"type": "assign", "var": "bugCount", "value": "0", "indent": 4},
        {"type": "assign", "var": "patchLevel", "value": "1", "indent": 4},
        {"type": "assign", "var": "graceFlag", "value": "True", "indent": 4},
        {"type": "comment", "text": "every loop is a prayer", "indent": 4},
        {"type": "while", "condition": "graceFlag", "indent": 4},
        {"type": "assign", "var": "bugCount", "value": "bugCount + patchLevel", "indent": 8},
        {"type": "if", "condition": "bugCount >= 3", "indent": 8},
        {"type": "assign", "var": "graceFlag", "value": "False", "indent": 12},
        {"type": "comment", "text": "even bugs are a kind of mercy", "indent": 12},
        {"type": "string_assign", "var": "errorSong", "value": "segfault", "indent": 4},
        {"type": "string_assign", "var": "encryptedWish", "value": "compile", "indent": 4},
        {"type": "return_stmt", "value": "bugCount", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "when the program ends", "indent": 0},
        {"type": "comment", "text": "we become the source again", "indent": 0},
        {"type": "assign", "var": "finalBuild", "value": "compileHeart()", "indent": 0},
        {"type": "assign", "var": "binarySoul", "value": "finalBuild", "indent": 0},
        {"type": "comment", "text": "always version 0.0.1 of ourselves", "indent": 0},
        {"type": "comment", "text": "never quite ready for release", "indent": 0},
    ],
}

# ======================================================================
# 4. SILENCE
# ======================================================================

SILENCE_TEMPLATE: Dict = {
    "theme": "silence",
    "title": "The Quiet Exception / 静默异常",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "silence is not the absence of sound", "indent": 0},
        {"type": "comment", "text": "it is the presence of listening", "indent": 0},
        {"type": "function_def", "name": "catchSilence", "params": "", "indent": 0},
        {"type": "comment", "text": "between two heartbeats a universe", "indent": 4},
        {"type": "assign", "var": "hushDepth", "value": "0", "indent": 4},
        {"type": "assign", "var": "stillPoint", "value": "1", "indent": 4},
        {"type": "assign", "var": "breathSpan", "value": "0", "indent": 4},
        {"type": "comment", "text": "we measure quiet in held breaths", "indent": 4},
        {"type": "for", "iter_target": "k", "range": "range(0, 5)", "indent": 4},
        {"type": "assign", "var": "hushDepth", "value": "hushDepth + stillPoint", "indent": 8},
        {"type": "if", "condition": "hushDepth == 3", "indent": 8},
        {"type": "assign", "var": "stillPoint", "value": "stillPoint + 1", "indent": 12},
        {"type": "comment", "text": "the pause between two notes is music", "indent": 8},
        {"type": "string_assign", "var": "muteColor", "value": "white", "indent": 4},
        {"type": "string_assign", "var": "quietShape", "value": "circle", "indent": 4},
        {"type": "return_stmt", "value": "breathSpan + hushDepth", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "some silences are louder than screams", "indent": 0},
        {"type": "comment", "text": "they are the exceptions we never catch", "indent": 0},
        {"type": "assign", "var": "quietResult", "value": "catchSilence()", "indent": 0},
        {"type": "assign", "var": "echoAnswer", "value": "quietResult", "indent": 0},
        {"type": "comment", "text": "in the static we found a signal", "indent": 0},
    ],
}

# ======================================================================
# 5. TIME
# ======================================================================

TIME_TEMPLATE: Dict = {
    "theme": "time",
    "title": "Clock Recursion / 时间递归",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "every second is a recursive call", "indent": 0},
        {"type": "comment", "text": "to the same function we never wrote", "indent": 0},
        {"type": "function_def", "name": "timeLoop", "params": "", "indent": 0},
        {"type": "comment", "text": "the past is just a cached result", "indent": 4},
        {"type": "assign", "var": "hourGlass", "value": "0", "indent": 4},
        {"type": "assign", "var": "clockTick", "value": "1", "indent": 4},
        {"type": "assign", "var": "memoryLeak", "value": "0", "indent": 4},
        {"type": "comment", "text": "we are always waiting for a timeout", "indent": 4},
        {"type": "while", "condition": "hourGlass < 4", "indent": 4},
        {"type": "assign", "var": "hourGlass", "value": "hourGlass + clockTick", "indent": 8},
        {"type": "assign", "var": "memoryLeak", "value": "memoryLeak + 1", "indent": 8},
        {"type": "comment", "text": "the stack grows deeper every dawn", "indent": 8},
        {"type": "if", "condition": "memoryLeak >= 2", "indent": 8},
        {"type": "assign", "var": "clockTick", "value": "clockTick + 1", "indent": 12},
        {"type": "string_assign", "var": "futureEcho", "value": "again", "indent": 4},
        {"type": "string_assign", "var": "pastWhisper", "value": "once", "indent": 4},
        {"type": "return_stmt", "value": "memoryLeak", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "time does not pass, it accumulates", "indent": 0},
        {"type": "comment", "text": "like uncollected garbage in the heap", "indent": 0},
        {"type": "assign", "var": "dayCount", "value": "timeLoop()", "indent": 0},
        {"type": "assign", "var": "infinityEdge", "value": "dayCount", "indent": 0},
        {"type": "comment", "text": "the clock has no base case", "indent": 0},
        {"type": "comment", "text": "only an endless recursion toward morning", "indent": 0},
    ],
}

# ======================================================================
# 6. STARLIGHT
# ======================================================================

STARLIGHT_TEMPLATE: Dict = {
    "theme": "starlight",
    "title": "Light-Year Function / 光年函数",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "every star is a distant variable", "indent": 0},
        {"type": "comment", "text": "assigned a value before we were born", "indent": 0},
        {"type": "function_def", "name": "starLight", "params": "", "indent": 0},
        {"type": "comment", "text": "we receive their light like old email", "indent": 4},
        {"type": "assign", "var": "lightYears", "value": "0", "indent": 4},
        {"type": "assign", "var": "starCount", "value": "1", "indent": 4},
        {"type": "assign", "var": "cosmosBreadth", "value": "0", "indent": 4},
        {"type": "comment", "text": "counting photons is a kind of prayer", "indent": 4},
        {"type": "for", "iter_target": "n", "range": "range(0, 6)", "indent": 4},
        {"type": "assign", "var": "lightYears", "value": "lightYears + starCount", "indent": 8},
        {"type": "if", "condition": "lightYears > 3", "indent": 8},
        {"type": "assign", "var": "starCount", "value": "starCount * 2", "indent": 12},
        {"type": "comment", "text": "the universe expands in logarithmic time", "indent": 8},
        {"type": "string_assign", "var": "starlightName", "value": "vega", "indent": 4},
        {"type": "string_assign", "var": "nebulaSong", "value": "pulse", "indent": 4},
        {"type": "return_stmt", "value": "cosmosBreadth + lightYears", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "when you look up at the night sky", "indent": 0},
        {"type": "comment", "text": "you are debugging the universe", "indent": 0},
        {"type": "assign", "var": "galaxyResult", "value": "starLight()", "indent": 0},
        {"type": "assign", "var": "photonPath", "value": "galaxyResult", "indent": 0},
        {"type": "comment", "text": "the light that reaches us is always", "indent": 0},
        {"type": "comment", "text": "a few million years out of date", "indent": 0},
    ],
}

# ======================================================================
# 7. MEMORY
# ======================================================================

MEMORY_TEMPLATE: Dict = {
    "theme": "memory",
    "title": "RAM Nostalgia / 内存往事",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "memories are allocated on the heap", "indent": 0},
        {"type": "comment", "text": "but nobody ever calls free()", "indent": 0},
        {"type": "function_def", "name": "memoryTrace", "params": "", "indent": 0},
        {"type": "comment", "text": "fragments of then stored in registers", "indent": 4},
        {"type": "assign", "var": "rememberedDays", "value": "0", "indent": 4},
        {"type": "assign", "var": "forgetRate", "value": "1", "indent": 4},
        {"type": "assign", "var": "ghostCount", "value": "0", "indent": 4},
        {"type": "comment", "text": "the past is a linked list of ghosts", "indent": 4},
        {"type": "while", "condition": "rememberedDays < 5", "indent": 4},
        {"type": "assign", "var": "rememberedDays", "value": "rememberedDays + forgetRate", "indent": 8},
        {"type": "assign", "var": "ghostCount", "value": "ghostCount + 1", "indent": 8},
        {"type": "comment", "text": "each pointer leads to another absence", "indent": 8},
        {"type": "if", "condition": "ghostCount >= 2", "indent": 8},
        {"type": "assign", "var": "forgetRate", "value": "forgetRate + 1", "indent": 12},
        {"type": "string_assign", "var": "oldAddress", "value": "kitchen", "indent": 4},
        {"type": "string_assign", "var": "oldPhoto", "value": "summer", "indent": 4},
        {"type": "return_stmt", "value": "ghostCount", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "some addresses still compile", "indent": 0},
        {"type": "comment", "text": "though the houses were torn down", "indent": 0},
        {"type": "assign", "var": "nostalgiaSum", "value": "memoryTrace()", "indent": 0},
        {"type": "assign", "var": "fadingLight", "value": "nostalgiaSum", "indent": 0},
        {"type": "comment", "text": "memory is the only language", "indent": 0},
        {"type": "comment", "text": "that runs without an interpreter", "indent": 0},
    ],
}

# ======================================================================
# 8. DREAM
# ======================================================================

DREAM_TEMPLATE: Dict = {
    "theme": "dream",
    "title": "Dream Thread / 梦境线程",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "dreams are threads spawned at midnight", "indent": 0},
        {"type": "comment", "text": "running in parallel with the waking world", "indent": 0},
        {"type": "function_def", "name": "dreamThread", "params": "", "indent": 0},
        {"type": "comment", "text": "the subconscious has no type checker", "indent": 4},
        {"type": "assign", "var": "dreamDepth", "value": "0", "indent": 4},
        {"type": "assign", "var": "lucidFlag", "value": "True", "indent": 4},
        {"type": "assign", "var": "wakeBorder", "value": "0", "indent": 4},
        {"type": "comment", "text": "falling is just a recursive descent", "indent": 4},
        {"type": "while", "condition": "lucidFlag", "indent": 4},
        {"type": "assign", "var": "dreamDepth", "value": "dreamDepth + 1", "indent": 8},
        {"type": "if", "condition": "dreamDepth > 3", "indent": 8},
        {"type": "assign", "var": "lucidFlag", "value": "False", "indent": 12},
        {"type": "comment", "text": "waking up is an unhandled exception", "indent": 12},
        {"type": "string_assign", "var": "dreamColor", "value": "amber", "indent": 4},
        {"type": "string_assign", "var": "nightSignal", "value": "sleep", "indent": 4},
        {"type": "return_stmt", "value": "wakeBorder + dreamDepth", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "every morning the thread pool resets", "indent": 0},
        {"type": "comment", "text": "but some dreams refuse to join()", "indent": 0},
        {"type": "assign", "var": "dawnResult", "value": "dreamThread()", "indent": 0},
        {"type": "assign", "var": "wakingState", "value": "dawnResult", "indent": 0},
        {"type": "comment", "text": "between sleep and awake there is a", "indent": 0},
        {"type": "comment", "text": "race condition we call consciousness", "indent": 0},
    ],
}

# ======================================================================
# 9. CITY
# ======================================================================

CITY_TEMPLATE: Dict = {
    "theme": "city",
    "title": "Urban Stack / 城市堆栈",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "the city is a stack of lighted windows", "indent": 0},
        {"type": "comment", "text": "each one a function waiting to return", "indent": 0},
        {"type": "function_def", "name": "cityPulse", "params": "", "indent": 0},
        {"type": "comment", "text": "traffic lights blink in semaphore", "indent": 4},
        {"type": "assign", "var": "streetCount", "value": "0", "indent": 4},
        {"type": "assign", "var": "neonLevel", "value": "1", "indent": 4},
        {"type": "assign", "var": "crowdFlow", "value": "0", "indent": 4},
        {"type": "comment", "text": "we route our lives through intersections", "indent": 4},
        {"type": "for", "iter_target": "j", "range": "range(0, 6)", "indent": 4},
        {"type": "assign", "var": "streetCount", "value": "streetCount + neonLevel", "indent": 8},
        {"type": "if", "condition": "streetCount >= 4", "indent": 8},
        {"type": "assign", "var": "neonLevel", "value": "neonLevel + 1", "indent": 12},
        {"type": "comment", "text": "every alley is an unoptimized path", "indent": 8},
        {"type": "string_assign", "var": "subwayLine", "value": "blue", "indent": 4},
        {"type": "string_assign", "var": "rooftopCode", "value": "42nd", "indent": 4},
        {"type": "return_stmt", "value": "crowdFlow + streetCount", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "at 3am even the skyline idles", "indent": 0},
        {"type": "comment", "text": "but the packets never stop flowing", "indent": 0},
        {"type": "assign", "var": "metroPulse", "value": "cityPulse()", "indent": 0},
        {"type": "assign", "var": "skylineSum", "value": "metroPulse", "indent": 0},
        {"type": "comment", "text": "we are all just IP addresses", "indent": 0},
        {"type": "comment", "text": "seeking a subnet to call home", "indent": 0},
    ],
}

# ======================================================================
# 10. FREEDOM
# ======================================================================

FREEDOM_TEMPLATE: Dict = {
    "theme": "freedom",
    "title": "Open Source / 开源",
    "code_type": "python",
    "code_lines": [
        {"type": "comment", "text": "freedom is a public method", "indent": 0},
        {"type": "comment", "text": "inherited by every breathing thing", "indent": 0},
        {"type": "function_def", "name": "unshackle", "params": "", "indent": 0},
        {"type": "comment", "text": "break the access modifiers of fear", "indent": 4},
        {"type": "assign", "var": "chainCount", "value": "4", "indent": 4},
        {"type": "assign", "var": "brokenLinks", "value": "0", "indent": 4},
        {"type": "assign", "var": "skyWidth", "value": "1", "indent": 4},
        {"type": "comment", "text": "every cage is just a scope block", "indent": 4},
        {"type": "while", "condition": "chainCount > 0", "indent": 4},
        {"type": "assign", "var": "chainCount", "value": "chainCount - 1", "indent": 8},
        {"type": "assign", "var": "brokenLinks", "value": "brokenLinks + 1", "indent": 8},
        {"type": "if", "condition": "brokenLinks >= 2", "indent": 8},
        {"type": "assign", "var": "skyWidth", "value": "skyWidth * 2", "indent": 12},
        {"type": "comment", "text": "the horizon has no curly braces", "indent": 8},
        {"type": "string_assign", "var": "freeSong", "value": "wind", "indent": 4},
        {"type": "string_assign", "var": "openPath", "value": "flight", "indent": 4},
        {"type": "return_stmt", "value": "brokenLinks * skyWidth", "indent": 4},
        {"type": "blank", "count": 1},
        {"type": "comment", "text": "open source your sorrow", "indent": 0},
        {"type": "comment", "text": "let the world fork your joy", "indent": 0},
        {"type": "assign", "var": "libertySum", "value": "unshackle()", "indent": 0},
        {"type": "assign", "var": "wideHorizon", "value": "libertySum", "indent": 0},
        {"type": "comment", "text": "the only license we need", "indent": 0},
        {"type": "comment", "text": "is written in our own breath", "indent": 0},
    ],
}

# ======================================================================
# Template registry
# ======================================================================

_TEMPLATES: Dict[str, Dict] = {
    "moonlight": MOONLIGHT_TEMPLATE,
    "ocean": OCEAN_TEMPLATE,
    "code": CODE_TEMPLATE,
    "silence": SILENCE_TEMPLATE,
    "time": TIME_TEMPLATE,
    "starlight": STARLIGHT_TEMPLATE,
    "memory": MEMORY_TEMPLATE,
    "dream": DREAM_TEMPLATE,
    "city": CITY_TEMPLATE,
    "freedom": FREEDOM_TEMPLATE,
}


# ======================================================================
# Public API
# ======================================================================

def list_themes() -> List[str]:
    """Return a list of available theme names."""
    return sorted(_TEMPLATES.keys())


def get_poem_template(theme: str) -> Dict:
    """Get the full template dictionary for a given theme.

    Args:
        theme: One of the names returned by :func:`list_themes`.

    Returns:
        The template dict with keys ``theme``, ``title``, ``code_type``,
        and ``code_lines``.

    Raises:
        KeyError: If *theme* is not a known theme name.
    """
    if theme not in _TEMPLATES:
        raise KeyError(
            f"Unknown theme '{theme}'. Available themes: {list_themes()}"
        )
    return _TEMPLATES[theme]


def generate_poem(theme: str, message: str, code_type: str = "python") -> str:
    """Generate a complete code poem with a hidden message.

    This is a convenience wrapper that fetches the template for *theme*
    and calls :func:`~poetsteg.encoder.encode`.

    Args:
        theme: The theme name (see :func:`list_themes`).
        message: The secret message to hide in the poem.
        code_type: ``"python"`` or ``"javascript"``.

    Returns:
        The complete code-poem string.
    """
    template = get_poem_template(theme)
    return encode(message, template, code_type=code_type)
