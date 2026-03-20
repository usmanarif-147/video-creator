"""
Script generator — parses a topic into structured scenes with narration,
keywords, visual styles, and text overlays.

This is a rule-based generator (no LLM needed). For more sophisticated scripts,
you can later plug in an LLM API here.
"""

import random

TRANSITIONS = ["crossfade", "slide_left", "slide_right", "wipe"]

VISUAL_STYLES = [
    "single_image",
    "single_image_kenburns",
    "single_image_pan",
    "multi_image",
    "text_with_image",
    "quote_frame",
]

# Templates per language for intro/body/outro patterns
TEMPLATES = {
    "en": {
        "intro": "Welcome to this video about {topic}. In the next few minutes, we'll explore everything you need to know.",
        "body": [
            "Let's dive into an important aspect of {topic}. {point}",
            "Here's something many people don't know about {topic}. {point}",
            "One of the key things to understand about {topic} is this. {point}",
        ],
        "outro": "That wraps up our deep dive into {topic}. If you found this helpful, don't forget to like and subscribe!",
        "keywords_prefix": "",
    },
    "hi": {
        "intro": "{topic} के बारे में इस वीडियो में आपका स्वागत है। अगले कुछ मिनटों में हम सब कुछ जानेंगे।",
        "body": [
            "{topic} का एक महत्वपूर्ण पहलू समझते हैं। {point}",
            "{topic} के बारे में कुछ ऐसा जो बहुत लोग नहीं जानते। {point}",
            "{topic} को समझने के लिए यह जानना ज़रूरी है। {point}",
        ],
        "outro": "{topic} पर हमारी चर्चा यहीं समाप्त होती है। अगर यह उपयोगी लगा तो लाइक और सब्सक्राइब करें!",
        "keywords_prefix": "",
    },
    "ur": {
        "intro": "{topic} کے بارے میں اس ویڈیو میں خوش آمدید۔ اگلے چند منٹوں میں ہم سب کچھ جانیں گے۔",
        "body": [
            "{topic} کا ایک اہم پہلو سمجھتے ہیں۔ {point}",
            "{topic} کے بارے میں کچھ ایسا جو بہت لوگ نہیں جانتے۔ {point}",
            "{topic} کو سمجھنے کے لیے یہ جاننا ضروری ہے۔ {point}",
        ],
        "outro": "{topic} پر ہماری بات یہاں ختم ہوتی ہے۔ اگر یہ مفید لگا تو لائک اور سبسکرائب کریں!",
        "keywords_prefix": "",
    },
}

# Finance-specific body points (used when topic contains finance keywords)
FINANCE_POINTS = [
    "Understanding your cash flow is the foundation of financial health.",
    "Budgeting doesn't mean restricting yourself — it means being intentional with your money.",
    "The power of compound interest can work for or against you.",
    "Diversification is key to managing investment risk.",
    "Emergency funds should cover at least three to six months of expenses.",
    "Tracking your spending reveals patterns you never noticed before.",
    "Investing early, even small amounts, makes a massive difference over time.",
    "Debt management strategies like the avalanche method save the most interest.",
]

GENERIC_POINTS = [
    "This concept has been gaining attention for good reason.",
    "Experts suggest taking a practical approach to this.",
    "The data tells an interesting story here.",
    "There are common misconceptions we need to address.",
    "Real-world examples help illustrate this perfectly.",
    "Here's how you can apply this knowledge in your daily life.",
]


def _extract_keywords(topic: str, narration: str) -> str:
    """Extract search keywords from topic and narration for image search."""
    # Take the topic words + first few meaningful words from narration
    words = topic.lower().split()
    # Add some narration context
    narration_words = [w for w in narration.lower().split()[:6] if len(w) > 3]
    combined = list(dict.fromkeys(words + narration_words))  # dedupe, preserve order
    return " ".join(combined[:5])


def generate_script_scenes(topic: str, language: str = "en", num_scenes: int = 5) -> list[dict]:
    """Generate structured scenes for a video script."""
    lang = language if language in TEMPLATES else "en"
    tmpl = TEMPLATES[lang]

    # Decide which point pool to use
    finance_keywords = {"finance", "money", "invest", "budget", "saving", "debt", "income", "expense", "bank", "stock"}
    is_finance = bool(finance_keywords & set(topic.lower().split()))
    points = FINANCE_POINTS if is_finance else GENERIC_POINTS
    random.shuffle(points)

    scenes = []

    # Scene 1: Intro
    scenes.append({
        "narration": tmpl["intro"].format(topic=topic),
        "keywords": topic,
        "duration": 6.0,
        "visual_style": "text_with_image",
        "text_overlay": topic,
        "transition": "crossfade",
    })

    # Body scenes
    body_count = max(1, num_scenes - 2)
    for i in range(body_count):
        body_tmpl = tmpl["body"][i % len(tmpl["body"])]
        point = points[i % len(points)]
        narration = body_tmpl.format(topic=topic, point=point)
        style = VISUAL_STYLES[i % len(VISUAL_STYLES)]

        scenes.append({
            "narration": narration,
            "keywords": _extract_keywords(topic, narration),
            "duration": 7.0,
            "visual_style": style,
            "text_overlay": "" if style != "quote_frame" else point,
            "transition": TRANSITIONS[i % len(TRANSITIONS)],
        })

    # Outro
    scenes.append({
        "narration": tmpl["outro"].format(topic=topic),
        "keywords": topic,
        "duration": 5.0,
        "visual_style": "single_image_kenburns",
        "text_overlay": "",
        "transition": "none",
    })

    return scenes
