import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cyan_project.settings')
django.setup()

from store.models import Product, Category, JournalPost

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_IMG = os.path.join(BASE_DIR, 'static', 'images')
PLACEHOLDER_DIR = os.path.join(STATIC_IMG, 'placeholder')
MEDIA_PROD = os.path.join(BASE_DIR, 'media', 'products')
MEDIA_JOURNAL = os.path.join(BASE_DIR, 'media', 'journal')
MEDIA_CAT = os.path.join(BASE_DIR, 'media', 'categories')

for d in [STATIC_IMG, PLACEHOLDER_DIR, MEDIA_PROD, MEDIA_JOURNAL, MEDIA_CAT]:
    os.makedirs(d, exist_ok=True)

# Helper function to generate luxury SVG assets in #050505, #3B0A6B, #00E5FF, and white
def create_svg(filename, title, subtitle, icon_type, bg_color="#050505", purple_color="#3B0A6B", cyan_color="#00E5FF"):
    icon_svg = ""
    if icon_type == "ring":
        icon_svg = f"""
        <!-- Ring Silhouette -->
        <circle cx="300" cy="300" r="110" stroke="{purple_color}" stroke-width="14" fill="none" opacity="0.9"/>
        <circle cx="300" cy="300" r="102" stroke="{cyan_color}" stroke-width="2" fill="none" opacity="0.85"/>
        <path d="M 285 180 L 315 180 L 325 210 L 275 210 Z" fill="{purple_color}"/>
        <!-- Gemstone Glowing Cyan -->
        <polygon points="300,150 325,180 300,205 275,180" fill="{cyan_color}" stroke="#ffffff" stroke-width="2" filter="url(#cyanGlow)"/>
        <line x1="275" y1="180" x2="325" y2="180" stroke="#ffffff" stroke-width="1.5" opacity="0.9"/>
        """
    elif icon_type == "necklace":
        icon_svg = f"""
        <!-- Necklace Pendant -->
        <path d="M 200 120 Q 300 280 400 120" stroke="{cyan_color}" stroke-width="3" fill="none" stroke-dasharray="6,4"/>
        <circle cx="300" cy="280" r="30" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        <circle cx="300" cy="280" r="15" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        <polygon points="300,265 308,280 300,295 292,280" fill="#ffffff"/>
        <line x1="300" y1="280" x2="300" y2="355" stroke="{cyan_color}" stroke-width="3"/>
        <circle cx="300" cy="360" r="8" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    elif icon_type == "earring":
        icon_svg = f"""
        <!-- Earring Silhouette -->
        <circle cx="250" cy="190" r="35" stroke="{purple_color}" stroke-width="10" fill="none"/>
        <circle cx="250" cy="190" r="35" stroke="{cyan_color}" stroke-width="2" fill="none"/>
        <path d="M 250 225 C 220 280 220 340 250 370 C 280 340 280 280 250 225 Z" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        <circle cx="250" cy="320" r="10" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        <!-- Symmetrical pair -->
        <circle cx="350" cy="190" r="35" stroke="{purple_color}" stroke-width="10" fill="none"/>
        <circle cx="350" cy="190" r="35" stroke="{cyan_color}" stroke-width="2" fill="none"/>
        <path d="M 350 225 C 320 280 320 340 350 370 C 380 340 380 280 350 225 Z" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        <circle cx="350" cy="320" r="10" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    elif icon_type == "cuff":
        icon_svg = f"""
        <!-- Sculptural Cuff -->
        <path d="M 210 240 C 190 320 300 400 390 320 C 420 280 400 230 380 220" stroke="{purple_color}" stroke-width="26" stroke-linecap="round" fill="none"/>
        <path d="M 225 245 C 205 315 305 385 375 325" stroke="{cyan_color}" stroke-width="5" fill="none"/>
        <circle cx="210" cy="240" r="14" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        <circle cx="380" cy="220" r="14" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    elif icon_type == "choker":
        icon_svg = f"""
        <!-- Monolith Choker -->
        <ellipse cx="300" cy="280" rx="140" ry="80" stroke="{purple_color}" stroke-width="18" fill="none"/>
        <ellipse cx="300" cy="280" rx="140" ry="80" stroke="{cyan_color}" stroke-width="3" fill="none"/>
        <rect x="265" y="335" width="70" height="46" rx="6" fill="{purple_color}" stroke="{cyan_color}" stroke-width="3"/>
        <circle cx="300" cy="358" r="12" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    elif icon_type == "editorial_1":
        icon_svg = f"""
        <circle cx="300" cy="260" r="120" stroke="{purple_color}" stroke-width="3" fill="none"/>
        <circle cx="300" cy="260" r="80" stroke="{cyan_color}" stroke-width="2" fill="none"/>
        <line x1="160" y1="260" x2="440" y2="260" stroke="{cyan_color}" stroke-width="1" opacity="0.6"/>
        <line x1="300" y1="120" x2="300" y2="400" stroke="{cyan_color}" stroke-width="1" opacity="0.6"/>
        <polygon points="300,210 340,260 300,310 260,260" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        <circle cx="300" cy="260" r="6" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    elif icon_type == "editorial_2":
        icon_svg = f"""
        <path d="M 180 320 C 240 180 360 180 420 320" stroke="{purple_color}" stroke-width="5" fill="none"/>
        <path d="M 200 340 C 260 220 340 220 400 340" stroke="{cyan_color}" stroke-width="2" fill="none"/>
        <circle cx="300" cy="180" r="28" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        <circle cx="300" cy="180" r="12" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    elif icon_type == "editorial_3":
        icon_svg = f"""
        <rect x="220" y="160" width="160" height="220" rx="4" stroke="{purple_color}" stroke-width="3" fill="none"/>
        <rect x="235" y="175" width="130" height="190" rx="2" stroke="{cyan_color}" stroke-width="1.5" fill="none"/>
        <circle cx="300" cy="270" r="45" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        <circle cx="300" cy="270" r="10" fill="{cyan_color}" filter="url(#cyanGlow)"/>
        """
    else:
        icon_svg = f"""
        <circle cx="300" cy="280" r="90" stroke="{purple_color}" stroke-width="8" fill="none"/>
        <circle cx="300" cy="280" r="90" stroke="{cyan_color}" stroke-width="2" fill="none"/>
        <polygon points="300,220 350,280 300,340 250,280" fill="{purple_color}" stroke="{cyan_color}" stroke-width="2"/>
        """

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="100%" height="100%">
  <defs>
    <radialGradient id="deepPurpleGlow" cx="50%" cy="45%" r="65%">
      <stop offset="0%" stop-color="{purple_color}" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="{purple_color}" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#050505" stop-opacity="1"/>
    </radialGradient>
    <filter id="cyanGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- Background Canvas -->
  <rect width="600" height="600" fill="#050505"/>
  <rect width="600" height="600" fill="url(#deepPurpleGlow)"/>

  <!-- Geometry Framing in Deep Purple -->
  <rect x="30" y="30" width="540" height="540" fill="none" stroke="{purple_color}" stroke-width="1.5" opacity="0.6"/>
  <!-- Corner Cyan Accents -->
  <line x1="30" y1="30" x2="60" y2="30" stroke="{cyan_color}" stroke-width="2"/>
  <line x1="30" y1="30" x2="30" y2="60" stroke="{cyan_color}" stroke-width="2"/>
  <line x1="570" y1="570" x2="540" y2="570" stroke="{cyan_color}" stroke-width="2"/>
  <line x1="570" y1="570" x2="570" y2="540" stroke="{cyan_color}" stroke-width="2"/>

  <!-- Icon Artwork -->
  {icon_svg}

  <!-- Typography Labels -->
  <text x="300" y="480" text-anchor="middle" font-family="'Cormorant Garamond', 'Times New Roman', serif" font-size="24" font-weight="400" fill="#ffffff" letter-spacing="3">{title.upper()}</text>
  <text x="300" y="510" text-anchor="middle" font-family="'Inter', sans-serif" font-size="11" font-weight="400" fill="{cyan_color}" letter-spacing="4">{subtitle.upper()}</text>
  <text x="300" y="530" text-anchor="middle" font-family="'Inter', sans-serif" font-size="9" font-weight="300" fill="#e0e0e0" opacity="0.5" letter-spacing="3">CYAN ATELIER · #050505 / #3B0A6B / #00E5FF</text>
</svg>"""

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(svg_content.strip())
    print(f"Updated SVG: {filename}")


# Create editorial SVGs
create_svg(os.path.join(STATIC_IMG, 'editorial-01.svg'), "Curated Stories", "Edition 01 · Origin", "editorial_1")
create_svg(os.path.join(STATIC_IMG, 'editorial-02.svg'), "Creative Perspectives", "Edition 02 · Dialogues", "editorial_2")
create_svg(os.path.join(STATIC_IMG, 'editorial-03.svg'), "A More Mindful Tomorrow", "Edition 03 · Metallurgy", "editorial_3")

# Create product SVGs
product_icons = {
    'the-sovereign-signet-ring': ('ring', 'The Sovereign Signet', 'Solid Vermeil & Topaz'),
    'oceanic-wave-sculpted-ring': ('ring', 'Oceanic Wave', 'Recycled Silver & Cyan Gem'),
    'astral-dual-band': ('ring', 'Astral Dual Band', 'Architectural Dual Band'),
    'the-serpentis-hammered-coil': ('ring', 'The Serpentis Coil', 'Hammered Sculpted Band'),
    'cyan-solitude-talisman-pendant': ('necklace', 'Cyan Solitude Talisman', 'Electric Cyan Specimen'),
    'lumiere-baroque-pearl-choker': ('necklace', 'Lumière Baroque Choker', 'Baroque Pearl & Toggle'),
    'ethereal-architectural-link-collar': ('necklace', 'Ethereal Link Collar', 'Heavyweight Interlocking Collar'),
    'aura-silhouette-teardrop-drops': ('earring', 'Aura Silhouette Drops', 'Sculptural Teardrop Pair'),
    'echo-sculpted-ribbed-hoops': ('earring', 'Echo Sculpted Hoops', 'Fluted Chubby Hoops'),
    'pave-starlight-huggie-pair': ('earring', 'Pavé Starlight Huggies', 'Electric Sparkle Huggies'),
    'nocturne-hand-braided-cuff': ('cuff', 'Nocturne Braided Cuff', 'Heavy Braided Cuff'),
    'tides-bezel-tennis-bracelet': ('cuff', 'Tides Bezel Bracelet', 'Cyan Bezel Articulated Band'),
    'the-cyan-monolith-articulated-choker': ('choker', 'The Cyan Monolith', 'Numbered Haute Centerpiece'),
}

for slug, (icon, title, sub) in product_icons.items():
    svg_filename = f"{slug}.svg"
    create_svg(os.path.join(MEDIA_PROD, svg_filename), title, sub, icon)
    create_svg(os.path.join(PLACEHOLDER_DIR, svg_filename), title, sub, icon)

# Create Category SVGs
cat_icons = {
    'rings': ('ring', 'Rings Collection', 'Demi-Fine Bands & Signets'),
    'necklaces': ('necklace', 'Necklaces & Pendants', 'Collars, Chains & Talismans'),
    'earrings': ('earring', 'Earrings Archive', 'Sculptural Drops & Hoops'),
    'bracelets': ('cuff', 'Bracelets & Cuffs', 'Heavy Cuffs & Bezel Bands'),
    'signature': ('choker', 'Signature Series', 'Haute Editorial Capsule'),
}

for c_slug, (icon, title, sub) in cat_icons.items():
    svg_filename = f"cat_{c_slug}.svg"
    create_svg(os.path.join(MEDIA_CAT, svg_filename), title, sub, icon)

# Create Journal SVGs
journal_icons = {
    'philosophy-of-demi-fine-metals': ('editorial_1', 'Philosophy of Metals', 'Enduring Demi-Fine Bridge'),
    'ethical-sourcing-australian-minerals': ('editorial_2', 'Between Tide and Gold', 'Alluvial Conscious Minerals'),
    'art-of-slow-adornment-care-rituals': ('editorial_3', 'The Art of Slow Adornment', 'Care, Wear & Patina'),
}

for j_slug, (icon, title, sub) in journal_icons.items():
    svg_filename = f"journal_{j_slug}.svg"
    create_svg(os.path.join(MEDIA_JOURNAL, svg_filename), title, sub, icon)

print("Updated all SVG graphics to new palette: #050505 / #3B0A6B / #00E5FF / #ffffff!")
