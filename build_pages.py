"""
Export the cyan Django storefront into static HTML/CSS/JS/media in `docs/`
for GitHub Pages hosting at https://codecraftdesigns158.github.io/cyan/
"""

import os
import re
import shutil
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cyan_project.settings')

import django

django.setup()

from django.test import Client
from store.models import Category, JournalPost, Product

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / 'docs'


def rewrite_urls(html: str, depth: int) -> str:
    """Convert root-relative Django URLs into depth-aware relative URLs."""
    prefix = './' if depth == 0 else ('../' * depth)

    def _replace(match: re.Match) -> str:
        attr = match.group(1)
        quote = match.group(2)
        raw_path = match.group(3)  # Everything after the leading '/'

        # Separate hash fragment and query string
        hash_part = ''
        if '#' in raw_path:
            raw_path, hash_frag = raw_path.split('#', 1)
            hash_part = f'#{hash_frag}'

        query_part = ''
        if '?' in raw_path:
            raw_path, query_str = raw_path.split('?', 1)
            query_part = f'?{query_str}'

        # Root '/' -> index.html
        if raw_path == '':
            target = f'{prefix}index.html{query_part}{hash_part}'
        elif raw_path.startswith(('static/', 'media/')):
            target = f'{prefix}{raw_path}{query_part}{hash_part}'
        elif raw_path.endswith('/'):
            target = f'{prefix}{raw_path}index.html{query_part}{hash_part}'
        else:
            target = f'{prefix}{raw_path}{query_part}{hash_part}'

        return f'{attr}={quote}{target}{quote}'

    # Match href="/...", src="/...", action="/..." (skip protocol-relative //...)
    pattern = re.compile(r'\b(href|src|action)=(["\'])/(?!/)([^"\']*)\2')
    return pattern.sub(_replace, html)


def collect_routes() -> list[tuple[str, Path, int]]:
    """Return list of (django_url, output_file_path, folder_depth)."""
    routes = [
        ('/', DOCS_DIR / 'index.html', 0),
        ('/shop/', DOCS_DIR / 'shop' / 'index.html', 1),
        ('/about/', DOCS_DIR / 'about' / 'index.html', 1),
        ('/journal/', DOCS_DIR / 'journal' / 'index.html', 1),
        ('/contact/', DOCS_DIR / 'contact' / 'index.html', 1),
        ('/cart/', DOCS_DIR / 'cart' / 'index.html', 1),
        ('/search/', DOCS_DIR / 'search' / 'index.html', 1),
        ('/login/', DOCS_DIR / 'login' / 'index.html', 1),
        ('/register/', DOCS_DIR / 'register' / 'index.html', 1),
    ]

    for cat in Category.objects.all():
        routes.append((f'/category/{cat.slug}/', DOCS_DIR / 'category' / cat.slug / 'index.html', 2))

    for prod in Product.objects.all():
        routes.append((f'/product/{prod.slug}/', DOCS_DIR / 'product' / prod.slug / 'index.html', 2))

    for post in JournalPost.objects.all():
        routes.append((f'/journal/{post.slug}/', DOCS_DIR / 'journal' / post.slug / 'index.html', 2))

    return routes


def patch_static_js(js_path: Path) -> None:
    """Allow Add-to-Cart feedback via localStorage when viewed on static GitHub Pages."""
    content = js_path.read_text(encoding='utf-8')
    static_cart_helper = """
/* GitHub Pages static fallback for Add-to-Cart preview */
(function () {
  const isStaticHost = window.location.hostname.endsWith('github.io') || window.location.protocol === 'file:';
  if (!isStaticHost) return;

  function getStaticCount() {
    return parseInt(localStorage.getItem('cyan_static_cart_count') || '0', 10) || 0;
  }

  function updateBadges(count) {
    document.querySelectorAll('.cart-count-badge').forEach((badge) => {
      badge.textContent = String(count);
      badge.style.display = count > 0 ? 'flex' : 'none';
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    updateBadges(getStaticCount());
  });

  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.js-add-to-cart');
    if (!btn) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    const qtyInput = document.querySelector('#pdp-quantity');
    const qty = qtyInput ? (parseInt(qtyInput.value, 10) || 1) : 1;
    const next = getStaticCount() + qty;
    localStorage.setItem('cyan_static_cart_count', String(next));
    updateBadges(next);
    if (typeof showToast === 'function') {
      showToast('Piece added to your collection.');
    }
  }, true);
})();
"""
    js_path.write_text(content + '\n' + static_cart_helper, encoding='utf-8')


def main() -> None:
    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    # Copy static & media assets
    shutil.copytree(BASE_DIR / 'static', DOCS_DIR / 'static')
    shutil.copytree(BASE_DIR / 'media', DOCS_DIR / 'media')

    patch_static_js(DOCS_DIR / 'static' / 'js' / 'main.js')

    # Prevent Jekyll processing on GitHub Pages
    (DOCS_DIR / '.nojekyll').write_text('', encoding='utf-8')

    client = Client(HTTP_HOST='127.0.0.1')
    routes = collect_routes()

    for url, out_path, depth in routes:
        resp = client.get(url)
        if resp.status_code != 200:
            raise RuntimeError(f'Failed rendering {url}: HTTP {resp.status_code}')
        out_path.parent.mkdir(parents=True, exist_ok=True)
        html = resp.content.decode('utf-8')
        rewritten = rewrite_urls(html, depth)
        out_path.write_text(rewritten, encoding='utf-8')

    print(f'Exported {len(routes)} static pages to {DOCS_DIR}')


if __name__ == '__main__':
    main()
