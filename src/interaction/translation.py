"""On-demand translation of user-generated text (comments, discussions).

Interface text is already localised with gettext; this module handles the
*content* the users write (comments, replies, discussion posts). When a reader
asks to translate a post, the server calls an online translator and returns
the result to the current UI language, mirroring the "Translate" button on
x.com.

Two backends, tried in order:

1. `deep-translator` -- feature-rich, but its Google backend scrapes the
   HTML page at ``translate.google.com/m``. Google frequently answers that
   with a 429 / ``sorry/index`` interstitial even when the network is fine,
   so it is kept for other providers but is not the default path.
2. Google's lightweight JSON endpoint
   ``translate.googleapis.com/translate_a/single`` -- plain JSON, no HTML
   scraping, no extra dependency. This is what the Translate button uses.

Both are optional at runtime: if the network is down or the endpoint fails,
`translate_text` raises `TranslationError` and the view returns a friendly
message instead of a 500.
"""

import hashlib
import logging

import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import translation

logger = logging.getLogger(__name__)


class TranslationError(Exception):
    """Raised when the text cannot be translated (network, rate limit, ...)."""


# Normalised Django language code -> Google Translate language code.
_LANGUAGE_MAP = {
    'en': 'en',
    'zh-hant': 'zh-TW',
    'zh-hans': 'zh-CN',
    'zh': 'zh-TW',
    'ja': 'ja',
    'ru': 'ru',
}

# Cache small, repeated requests (e.g. a user toggling back and forth).
_CACHE_TTL = 60 * 60 * 24

# Google's public JSON endpoint (the one the web widget itself calls).
_JSON_ENDPOINT = 'https://translate.googleapis.com/translate_a/single'
_REQUEST_TIMEOUT = 10


def target_language_code() -> str:
    """Return the Google-Translate code for the currently active UI language."""
    active = translation.get_language() or 'en'
    return _LANGUAGE_MAP.get(active, active.split('-')[0])


def _cache_key(text: str, target: str) -> str:
    digest = hashlib.md5(f'{target}:{text}'.encode('utf-8')).hexdigest()
    return f'bt:{target}:{digest}'


def _translate_with_google_json(text: str, target: str) -> str:
    """Call Google's lightweight JSON endpoint and join the returned segments.

    The response is a nested list; ``data[0]`` is a list of
    ``[translated_segment, original_segment, ...]`` tuples.
    """
    response = requests.get(
        _JSON_ENDPOINT,
        params={'client': 'gtx', 'sl': 'auto', 'tl': target, 'dt': 't', 'q': text},
        timeout=_REQUEST_TIMEOUT,
        headers={'User-Agent': 'Mozilla/5.0'},
    )
    if response.status_code == 429:
        raise TranslationError('Translation rate limit reached. Please try again later.')
    if response.status_code != 200:
        raise TranslationError(
            f'Translation service returned HTTP {response.status_code}.')
    response.encoding = 'utf-8'
    try:
        data = response.json()
        segments = data[0] or []
        return ''.join(seg[0] for seg in segments if seg and seg[0])
    except (ValueError, IndexError, KeyError, TypeError) as exc:
        raise TranslationError(
            'Translation service returned an unexpected response.') from exc


def _translate_with_deep_translator(text: str, target: str) -> str:
    """Fallback: `deep-translator`'s Google backend (optional dependency)."""
    try:
        from deep_translator import GoogleTranslator
    except Exception as exc:  # pragma: no cover - import guard
        raise TranslationError('Translation service is unavailable.') from exc
    return GoogleTranslator(source='auto', target=target).translate(text)


def _backend_enabled(name: str) -> bool:
    """Whether `name` is in the allow-list (all enabled by default)."""
    backends = getattr(settings, 'TRANSLATION_BACKENDS', None)
    if backends is None:
        return True
    return name in backends


def translate_text(text: str, target: str | None = None) -> str:
    """Translate `text` into `target` (defaults to the active UI language).

    Source language is auto-detected. Results are cached in Django's cache
    framework keyed by a hash of the content so the same comment is only
    translated once per language.
    """
    text = (text or '').strip()
    if not text:
        return ''
    target = target or target_language_code()
    if not target:
        raise TranslationError('No target language available.')

    cache_key = _cache_key(text, target)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    backends = (
        ('google_json', _translate_with_google_json),
        ('deep_translator', _translate_with_deep_translator),
    )

    failures = []
    for name, backend in backends:
        if not _backend_enabled(name):
            continue
        try:
            result = backend(text, target)
        except Exception as exc:  # TranslationError or any transport error
            logger.warning('%s backend failed (%s): %s', name, target, exc)
            failures.append(str(exc))
            continue
        if not result:
            failures.append('Translation returned no text.')
            continue
        cache.set(cache_key, result, _CACHE_TTL)
        return result

    if not failures:
        raise TranslationError('Translation service is unavailable.')
    # Surface the last concrete reason (usually the most specific one).
    raise TranslationError(failures[-1])
