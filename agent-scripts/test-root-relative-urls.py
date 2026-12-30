import importlib.util
import unittest
from pathlib import Path


spec = importlib.util.spec_from_file_location("root_relative_urls", Path(__file__).with_name("root-relative-urls.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class RootRelativeURLsTest(unittest.TestCase):
    def test_html_preserves_destinations_and_non_url_content(self):
        content = (
            '<head><style>.x { background: url(../../img.png?x=1#y); }</style></head>\r\n'
            '<a href="../../about/index.html?q=1&amp;x=2#top">link</a>'
            '<img src="../img.png" srcset="../small.png 300w, ../large.png 800w" '
            'style="background:url(../bg.png)">'
            '<a href="#section">section</a><a href="?q=1">query</a>'
            '<script>const text = "href=\'../unchanged\'";</script><!-- <a href="../comment"> -->'
        )
        expected = (
            '<head><style>.x { background: url(/img.png?x=1#y); }</style></head>\r\n'
            '<a href="/about/index.html?q=1&amp;x=2#top">link</a>'
            '<img src="/a/img.png" srcset="/a/small.png 300w, /a/large.png 800w" '
            'style="background:url(/a/bg.png)">'
            '<a href="#section">section</a><a href="?q=1">query</a>'
            '<script>const text = "href=\'../unchanged\'";</script><!-- <a href="../comment"> -->'
        )
        base = "https://archive.invalid/a/b/index.html"
        result = module.HTMLURLs(content, base).result()
        self.assertEqual(result, expected)
        self.assertEqual(module.HTMLURLs(result, base).result(), result)

    def test_stylesheet_urls_preserve_external_and_fragment_references(self):
        base = "https://archive.invalid/css/theme/main.css"
        css = 'url("../font.woff#font") url(/logo.svg) url(https://example.com/a) url(#filter)'
        self.assertEqual(
            module.css_urls(css, base),
            'url("/css/font.woff#font") url(/logo.svg) url(https://example.com/a) url(#filter)',
        )

    def test_unsupported_srcset_fails(self):
        with self.assertRaises(ValueError):
            module.srcset_urls("data:image/png;base64,abc 1x", "https://archive.invalid/")


if __name__ == "__main__":
    unittest.main()
