from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from decimal import Decimal
from store.models import Category, Product, Review, JournalPost


class Command(BaseCommand):
    help = 'Seeds database with realistic demi-fine jewelry products, categories, reviews, and editorial journal stories for cyan.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Initializing seed process for Cyan Demi-Fine Jewelry..."))

        # Create superuser if none exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'concierge@cyan-jewelry.com', 'admin123')
            self.stdout.write(self.style.SUCCESS("Created admin user (username: 'admin', password: 'admin123')"))

        # Seed Categories
        categories_data = [
            {
                'name': 'Rings',
                'slug': 'rings',
                'description': 'Sculptural silhouettes crafted in heavyweight 18k gold vermeil and sterling silver, crowned with ethically mined stones.'
            },
            {
                'name': 'Necklaces & Pendants',
                'slug': 'necklaces',
                'description': 'Fluid chains, tactile chokers, and solitary talisman pendants designed to rest close against bare collarbones.'
            },
            {
                'name': 'Earrings',
                'slug': 'earrings',
                'description': 'From quiet micro-huggies to bold architectural drops, each pair balances weightlessness with dramatic presence.'
            },
            {
                'name': 'Bracelets & Cuffs',
                'slug': 'bracelets',
                'description': 'Cast in solid recycled sterling silver and thick gold layers, articulating everyday movement with effortless elegance.'
            },
            {
                'name': 'Signature Edition',
                'slug': 'signature',
                'description': 'Our seasonal haute-editorial demi-fine capsule exploring oceanic topography and raw earth minerals.'
            },
        ]

        categories = {}
        for cat_info in categories_data:
            cat, created = Category.objects.get_or_create(
                slug=cat_info['slug'],
                defaults={'name': cat_info['name'], 'description': cat_info['description']}
            )
            categories[cat_info['slug']] = cat
            status = "Created" if created else "Existing"
            self.stdout.write(f"  {status} category: {cat.name}")

        # Seed Products
        products_data = [
            {
                'category': categories['rings'],
                'name': 'The Sovereign Signet Ring',
                'slug': 'the-sovereign-signet-ring',
                'material': '18K Yellow Gold Vermeil, Natural White Topaz',
                'short_description': 'A monumental heirloom signet carved with subtle brushed facets and a flush-set white topaz.',
                'description': 'Substantial yet intimate, The Sovereign Signet explores classical regalia reimagined for the modern silhouette. Hand-finished in dense 18K yellow gold vermeil over 925 recycled sterling silver, this ring features an understated rectangular face and a solitary brilliant-cut white topaz nestled at its core. Wear as a statement pinky or index accent.',
                'price': Decimal('195.00'),
                'sale_price': None,
                'stock': 22,
                'is_featured': True,
                'is_new': False,
            },
            {
                'category': categories['rings'],
                'name': 'Oceanic Wave Sculpted Ring',
                'slug': 'oceanic-wave-sculpted-ring',
                'material': 'Recycled 925 Sterling Silver, Teal Tourmaline',
                'short_description': 'Fluid, molten-contour band crowned with an Australian teal tourmaline.',
                'description': 'Inspired by the undulating surface tension of deep coastal waters. This sculpted band is cast through lost-wax technique in 100% recycled sterling silver, cradling an untreated teal tourmaline stone with hues ranging from deep ocean cyan to forest emerald.',
                'price': Decimal('165.00'),
                'sale_price': Decimal('138.00'),
                'stock': 14,
                'is_featured': True,
                'is_new': True,
            },
            {
                'category': categories['rings'],
                'name': 'Astral Dual Band',
                'slug': 'astral-dual-band',
                'material': '18K Gold Vermeil, Lab-Grown Baguette Diamond',
                'short_description': 'Parallel architectural bands separated by intentional negative space.',
                'description': 'A study in balance and geometric suspension. Two razor-slim 18K vermeil bands are joined seamlessly at the base, creating the illusion of a floating baguette diamond suspended between two horizons.',
                'price': Decimal('220.00'),
                'sale_price': None,
                'stock': 9,
                'is_featured': False,
                'is_new': True,
            },
            {
                'category': categories['rings'],
                'name': 'The Serpentis Hammered Coil',
                'slug': 'the-serpentis-hammered-coil',
                'material': '18K Gold Vermeil & Matte Antique Finish',
                'short_description': 'Wraparound serpentine form textured with tactile hand-hammered indentations.',
                'description': 'Evoking ancient Mediterranean talismans, this wrap ring coils around the finger with ergonomic poise. Every single indentation is individually struck by our master smiths in small, unhurried batches.',
                'price': Decimal('155.00'),
                'sale_price': None,
                'stock': 18,
                'is_featured': True,
                'is_new': False,
            },
            {
                'category': categories['necklaces'],
                'name': 'Cyan Solitude Talisman Pendant',
                'slug': 'cyan-solitude-talisman-pendant',
                'material': '18K Gold Vermeil, Deep Sea Teal Sapphire',
                'short_description': 'A weighted organic medallion holding a rare cushion-cut teal sapphire.',
                'description': 'The emblematic talisman of our house. Suspended from an adjustable 50cm Venetian box chain, this rounded organic pendant captures raw molten texture on its reverse and an unheated deep sea teal sapphire on its mirror-polished face.',
                'price': Decimal('275.00'),
                'sale_price': None,
                'stock': 12,
                'is_featured': True,
                'is_new': True,
            },
            {
                'category': categories['necklaces'],
                'name': 'Lumière Baroque Pearl Choker',
                'slug': 'lumiere-baroque-pearl-choker',
                'material': 'Sustainably Farmed Tahitian Baroque Pearls, 14K Gold Lock',
                'short_description': 'Lustrous, naturally irregular freshwater pearls secured with a sculpted cyan toggle.',
                'description': 'Rejecting sterile uniformity, each Lumière necklace showcases organic baroque pearls hand-knotted on pure silk thread. Each pearl possesses its own luminous iridescence with shimmering undertones of green, silver, and lavender.',
                'price': Decimal('320.00'),
                'sale_price': Decimal('285.00'),
                'stock': 8,
                'is_featured': True,
                'is_new': False,
            },
            {
                'category': categories['necklaces'],
                'name': 'Ethereal Architectural Link Collar',
                'slug': 'ethereal-architectural-link-collar',
                'material': 'Heavy Gauge 925 Sterling Silver & Rhodium Dip',
                'short_description': 'Bold interlocking curb links engineered to drape fluidly around the collarbone.',
                'description': 'A masterwork of modernist metallurgy. Custom-engineered links interlock with frictionless movement, coated in a protective anti-tarnish rhodium layer that catches low ambient candlelight.',
                'price': Decimal('340.00'),
                'sale_price': None,
                'stock': 7,
                'is_featured': False,
                'is_new': True,
            },
            {
                'category': categories['earrings'],
                'name': 'Aura Silhouette Teardrop Drops',
                'slug': 'aura-silhouette-teardrop-drops',
                'material': '18K Yellow Gold Vermeil, Green Chrysoprase',
                'short_description': 'Hollow-cast sculptural drops with gentle motion and verdant chalcedony.',
                'description': 'Designed to capture light with every subtle head tilt. Despite their bold volume, the Aura Drops are electroformed hollow for featherweight day-to-night comfort, framing the jawline with translucent green chrysoprase.',
                'price': Decimal('185.00'),
                'sale_price': None,
                'stock': 15,
                'is_featured': True,
                'is_new': True,
            },
            {
                'category': categories['earrings'],
                'name': 'Echo Sculpted Ribbed Hoops',
                'slug': 'echo-sculpted-ribbed-hoops',
                'material': '18K Solid Gold Vermeil 3.0 Microns',
                'short_description': 'Tactile chubby hoops featuring grooved fluting inspired by classical pillars.',
                'description': 'A staple redefined. These chunky 22mm hoops feature delicate accordion-fluted contours that refract light dynamically. Equipped with a secure snap-bar closure crafted from surgical titanium for sensitive ears.',
                'price': Decimal('140.00'),
                'sale_price': Decimal('120.00'),
                'stock': 25,
                'is_featured': True,
                'is_new': False,
            },
            {
                'category': categories['earrings'],
                'name': 'Pavé Starlight Huggie Pair',
                'slug': 'pave-starlight-huggie-pair',
                'material': 'Recycled Sterling Silver, DEF Moissanite',
                'short_description': 'Snug everyday huggies micro-set with high-brilliance DEF lab moissanite.',
                'description': 'Effortless and luminous. These 10mm inner diameter huggies sit snugly against the earlobe, blanketed in a double row of micro-pavé lab moissanites that rival natural diamonds in fire and clarity.',
                'price': Decimal('115.00'),
                'sale_price': None,
                'stock': 30,
                'is_featured': False,
                'is_new': False,
            },
            {
                'category': categories['bracelets'],
                'name': 'Nocturne Hand-Braided Cuff',
                'slug': 'nocturne-hand-braided-cuff',
                'material': 'Solid 925 Sterling Silver, Dark Patina Accent',
                'short_description': 'Heavyweight twisted silver wires with burnished terminals.',
                'description': 'Eight strands of gauge-matched recycled silver wires are manually braided under tension, then cold-forged into an open cuff. The deep crevices have been selectively oxidized to impart an heirloom patina of depth.',
                'price': Decimal('290.00'),
                'sale_price': None,
                'stock': 10,
                'is_featured': True,
                'is_new': True,
            },
            {
                'category': categories['bracelets'],
                'name': 'Tides Bezel Tennis Bracelet',
                'slug': 'tides-bezel-tennis-bracelet',
                'material': '18K Gold Vermeil, Teal Spinel Crystals',
                'short_description': 'Seamless bezel cups articulating deep teal stones with fluid wrist drape.',
                'description': 'Our reinterpretation of the iconic tennis bracelet. Each round-cut teal spinel is enclosed in a protective smooth bezel rim, avoiding catch on fine silks and cashmeres. Finished with our signature safety barrel clasp.',
                'price': Decimal('360.00'),
                'sale_price': Decimal('310.00'),
                'stock': 6,
                'is_featured': True,
                'is_new': False,
            },
            {
                'category': categories['signature'],
                'name': 'The Cyan Monolith Articulated Choker',
                'slug': 'the-cyan-monolith-articulated-choker',
                'material': 'Heavy 18K Gold Vermeil & Raw Rough Tourmaline',
                'short_description': 'Limited Haute Edition — numbered centerpiece featuring raw uncut tourmaline.',
                'description': 'The crowning jewel of the Cyan Signature Archive. Numbered in an edition of fifty worldwide, this collar features an uncut organic emerald-teal tourmaline specimen anchored between forged vermeil plates.',
                'price': Decimal('680.00'),
                'sale_price': None,
                'stock': 4,
                'is_featured': True,
                'is_new': True,
            },
        ]

        products = []
        for p_info in products_data:
            prod, created = Product.objects.update_or_create(
                slug=p_info['slug'],
                defaults=p_info
            )
            products.append(prod)
            status = "Created" if created else "Updated"
            self.stdout.write(f"  {status} product: {prod.name} (${prod.price})")

        # Seed Sample Reviews
        sample_reviews = [
            ("The Sovereign Signet Ring", "Elena Rostova", "elena@studio-nord.com", 5,
             "The weight and finish are breathtaking. There is a quiet confidence in how the topaz catches dawn light. It hasn't left my pinky since the velvet parcel arrived."),
            ("The Sovereign Signet Ring", "Julian Vane", "julian@vane.co", 5,
             "Exquisite craft. The vermeil has an authentic warm glow rather than the brassy hue you see in commercial jewelry. Demi-fine at its absolute peak."),
            ("Cyan Solitude Talisman Pendant", "Claire de Montfort", "claire@atelier-m.fr", 5,
             "The teal hue of the sapphire is mesmerizing — it shifts with the atmospheric lighting from slate cyan to moss emerald. Worth every single cent."),
            ("Oceanic Wave Sculpted Ring", "Soren Lind", "soren@archidesign.dk", 5,
             "Subtle, sculptural curves that feel tailor-made for architects. The molten finish feels like cold liquid metal caught in stasis."),
            ("Echo Sculpted Ribbed Hoops", "Maya Lin", "maya@curator.art", 5,
             "Incredibly lightweight on the lobe despite looking substantial and expensive. Clasp click is crisp and reassuring."),
            ("Lumière Baroque Pearl Choker", "Naomi Campbell-Wong", "naomi@wong.org", 5,
             "Every single pearl is full of life and character. The toggle clasp is an artwork in itself."),
            ("Tides Bezel Tennis Bracelet", "Alexandra Grey", "alex@greydesign.com", 5,
             "A stunning piece that never catches on my knitwear. The teal stones are deeply reflective and serene."),
        ]

        for p_name, reviewer, email, rating, comment in sample_reviews:
            try:
                prod = Product.objects.get(name=p_name)
                Review.objects.get_or_create(
                    product=prod,
                    email=email,
                    defaults={'name': reviewer, 'rating': rating, 'comment': comment}
                )
            except Product.DoesNotExist:
                continue

        # Seed Editorial Journal Posts
        journal_posts_data = [
            {
                'title': 'Form & Resonance: The Philosophy of Demi-Fine Metals',
                'slug': 'philosophy-of-demi-fine-metals',
                'subtitle': 'Why demi-fine bridge luxury has become the defining canvas for thoughtful, enduring personal adornment.',
                'author': 'Alix Fontaine, Head of Design',
                'read_time': '5 min read',
                'category': 'Philosophy',
                'excerpt': 'In an era of fleeting hyper-consumption, demi-fine jewelry occupies a sacred sanctuary between impermanent costume trinkets and inaccessible vault-locked high jewelry.',
                'content': """
In an era of fleeting hyper-consumption, demi-fine jewelry occupies a sacred sanctuary between impermanent costume trinkets and inaccessible vault-locked high jewelry. At cyan, demi-fine is not a compromise—it is a conscious ideological declaration.

By uniting thick layers of pure 18-karat gold with certified 100% recycled sterling silver cores, our pieces inherit the tactile gravity, warmth, and resilience of fine gold, while maintaining an approachable freedom of daily intimacy. You do not store cyan in a safe deposit box for rare galas; you wear it while brewing morning espresso, sketching late into the twilight, and plunging fingers into cold ocean currents.

We believe beauty matures with skin contact. As our vermeil is polished by the natural friction of your daily movements, each curve acquires its own private cartography—a living archive of the life you choose to live.
                """
            },
            {
                'title': 'Between Tide and Gold: Ethical Sourcing in Australian Mineral Basins',
                'slug': 'ethical-sourcing-australian-minerals',
                'subtitle': 'A journey into the subterranean origins of our signature teal sapphires and low-impact artisanal alluvial mining.',
                'author': 'Sebastian Cole, Materials Curator',
                'read_time': '7 min read',
                'category': 'Provenance',
                'excerpt': 'Our obsession with deep teal was born on the wind-swept volcanic plateaus of Central Queensland, where ancient geothermal flows crystallized rare parti-color sapphires.',
                'content': """
Our obsession with deep teal was born on the wind-swept volcanic plateaus of Central Queensland, where ancient geothermal flows crystallized rare parti-color and teal sapphires millions of years ago.

Unlike massive industrial strip mines, our gemstone partners operate family-owned alluvial claims that leave near-zero chemical runoff and restore native topsoil upon completion. Each sapphire is recovered through gravitational water panning and inspected without synthetic irradiation or beryllium heat enhancement.

When you look into a Cyan teal sapphire, you are gazing into the unadulterated alchemy of iron and titanium locked in corundum crystal. No two stones will ever share the identical ratio of deep ocean blue to crystalline foliage green.
                """
            },
            {
                'title': 'The Art of Slow Adornment: Care Rituals for Lifelong Wear',
                'slug': 'art-of-slow-adornment-care-rituals',
                'subtitle': 'Practical wisdom, gentle cleaning, and thoughtful storage techniques to preserve the luminous sheen of your vermeil heirlooms.',
                'author': 'Cyan Atelier Care Team',
                'read_time': '4 min read',
                'category': 'Rituals',
                'excerpt': 'Jewelry is an intimate physical companion. Taking moments to clean, polish, and lovingly store your demi-fine pieces transforms maintenance into a quiet meditative ritual.',
                'content': """
Jewelry is an intimate physical companion. Taking moments to clean, polish, and lovingly store your demi-fine pieces transforms maintenance into a quiet meditative ritual.

To keep your 18K vermeil and natural gemstones radiant across decades, we recommend a few fundamental tenets:

1. The Last On, First Off Rule: Always apply fragrances, hair elixirs, and creams before donning your pieces, allowing alcohols and oils to fully absorb.
2. The Lukewarm Soak: Once monthly, submerge your pieces in warm water with a single drop of mild pH-neutral soap. Use an ultra-soft camel-hair brush to softly dislodge micro-dust from beneath stone settings.
3. Dark and Dry Havens: When retiring for the night, lay your treasures flat inside the anti-tarnish micro-suede pouch provided with each cyan parcel.
                """
            },
        ]

        for j_info in journal_posts_data:
            j_post, created = JournalPost.objects.update_or_create(
                slug=j_info['slug'],
                defaults=j_info
            )
            status = "Created" if created else "Updated"
            self.stdout.write(f"  {status} journal article: {j_post.title}")

        self.stdout.write(self.style.SUCCESS("Successfully seeded Cyan with luxury demi-fine jewelry catalog, reviews, and journal articles!"))
