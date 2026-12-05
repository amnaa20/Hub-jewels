"""Product catalog: 5 sections x 20 products = 100 products.

Photos are real jewellery photos from Unsplash (free licence), linked directly.
Format of each product line:  name | description | price | old_price (0 = none) | stock | featured(1/0)
The 12 original products keep their exact names so existing databases are not duplicated.
"""

U = "https://images.unsplash.com/photo-{}?auto=format&fit=crop&w=800&q=75"

# photo pools per category (real Unsplash photo ids)
POOLS = {
    "Necklaces": [
        "1783541507490-edb026e2a961", "1601121141461-9d6647bca1ed", "1771734065116-61e16b353ded",
        "1620656798579-1984d9e87df7", "1780565336527-34922b59aa57", "1773929345739-94db8a4ccd0c",
        "1569397288884-4d43d6738fbd", "1786052337650-9e1c0dd01f5e", "1601121141418-c1caa10a2a0b",
        "1623321673989-830eff0fd59f", "1611591437281-460bfbe1220a",
    ],
    "Rings": [
        "1633934542430-0905ccb5f050", "1605100804763-247f67b3557e", "1769374072486-a6c0511b7dee",
        "1603561591411-07134e71a2a9", "1543294001-f7cd5d7fb516", "1762505464779-17f78cbfa8b4",
        "1762505464529-1a37df13674f", "1481980235850-66e47651e431", "1512163143273-bde0e3cc7407",
        "1763129636638-615f11f1ad80", "1608508644127-ba99d7732fee", "1617038260897-41a1f14a8ca0",
        "1689367436629-1d288f1e23b6", "1615655114865-4cc1bda5901e",
    ],
    "Earrings": [
        "1617038220319-276d3cfab638", "1779238226196-9ff713a9e4f6", "1764181106586-1ca290a3a395",
        "1778182553300-7593326ca29d", "1693212793204-bcea856c75fe", "1652766540048-de0a878a3266",
        "1777999745582-781ebbd8c7b9",
    ],
    "Bracelets": [
        "1633810543462-77c4a3b13f07", "1777999802051-f6f0296e76af", "1778000000743-87e855360c51",
        "1775212429587-82779c6f8775", "1777817117657-d2fa6aacef06", "1786052347285-3ad7f12c738f",
        "1721206624492-3d05631471ea", "1679156271456-d6068c543ee7", "1629224316810-9d8805b95e76",
    ],
    "Sets": [
        "1722410180687-b05b50922362", "1722410180670-b6d5a2e704fa", "1705326452390-3ecf6070595f",
        "1603974372039-adc49044b6bd", "1685970731194-e27b477e87ba", "1722410180644-5955f83ec8b1",
    ],
}

# the original 12 products keep their original photos
FIXED = {
    "Noor Pearl Necklace": "1595345705177-ffe090eb0784",
    "Zarina Gold Choker": "1611107683227-e9060eccd846",
    "Rani Layered Necklace": "1586115180241-b3e4f01ed837",
    "Mehr Rose Ring": "1611955167811-4711904bb9f8",
    "Aaliya Solitaire Ring": "1598560917807-1bae44bd2be8",
    "Jhumka Bahar Earrings": "1590166223826-12dee1677420",
    "Chandni Drop Earrings": "1535632066927-ab7c9ab60908",
    "Noor Stud Earrings": "1787520309842-6a8e4b7cdd7f",
    "Sitara Charm Bracelet": "1602173574767-37ac01994b2a",
    "Gul Kangan Bangle Set": "1758995116383-f51775896add",
    "Meher Bridal Set": "1758995115857-2de1eb6283d0",
    "Pari Minimal Set": "1763256614589-199db7a3bd51",
}

RAW = {
"Necklaces": """
Noor Pearl Necklace|Hand-strung freshwater pearls with a gold-plated clasp. Soft, luminous and made for evenings.|4800|5900|12|1
Zarina Gold Choker|A statement choker with delicate filigree inspired by old-city bazaar craft.|6500|0|6|1
Rani Layered Necklace|Three delicate layers in one piece, no tangling.|4200|0|8|0
Laiba Heart Pendant|A tiny heart pendant on a fine gold-tone chain. Sweet enough for every day.|2200|2600|25|1
Sahar Beaded Mala|Colourful hand-beaded mala with gold spacers, lovely over plain kurtas.|2900|0|14|0
Anaya Opal Pendant|Milky opal-look stone in a slim gold frame. Calm and elegant.|3400|3900|11|0
Mahira Kundan Rani Haar|Long kundan-style haar with pearl drops, made for shaadi season.|9800|11500|5|1
Hoor Dainty Chain|Ultra-fine chain that sits close to the collarbone. Layer it or wear it alone.|1800|0|30|0
Zoya Crystal Collar|Sparkling crystal collar necklace that lights up a plain neckline.|5400|6200|7|0
Ayra Moon Pendant|Crescent moon pendant, anti-tarnish finish, adjustable chain.|2500|0|18|0
Maryam Temple Necklace|Antique-gold temple style necklace with intricate carving.|7600|8900|6|0
Iqra Lariat Chain|Open-end lariat you can knot, drape or wrap. Three looks in one.|2700|0|16|0
Dua Initial Necklace|A gold-tone initial pendant, a gift that feels personal. Message us your letter.|2600|0|22|1
Sania Polki Choker|Polki-style choker with a deep red centre stone. Statement piece for dawats.|8400|9900|4|0
Hina Bead Strand|Single-strand gold bead necklace. Light, simple, always right.|2100|0|27|0
Rimsha Eye-Charm Necklace|Evil-eye charm on a delicate chain. Pretty and protective.|2300|2700|20|0
Fiza Gold Coin Necklace|Vintage coin-style pendant with a rich antique finish.|3800|0|10|0
Aleena Teardrop Pendant|Glassy teardrop stone that catches the light. Simple, graceful.|3100|3600|13|0
Kainat Starlight Chain|Tiny star charms scattered on a fine chain. Night-sky vibes.|2400|0|19|0
Bisma Pearl Choker|Soft pearl choker with an adjustable clasp. Chic with open necklines.|3700|4300|9|0
""",
"Rings": """
Mehr Rose Ring|Rose-gold plated band with a single blush stone. Everyday luxury.|2400|2900|20|1
Aaliya Solitaire Ring|Clean silver-tone solitaire, adjustable fit, tarnish resistant.|2100|0|15|0
Noor-ul-Ain Halo Ring|Round stone surrounded by a sparkling halo. Looks far more expensive than it is.|3200|3800|12|1
Sana Twist Band|Twisted gold-tone band, a classic that goes with everything.|1500|0|30|0
Zara Stackable Set|Set of three slim stackable rings. Wear together or apart.|2600|3100|18|0
Ayesha Emerald Ring|Deep green stone in a gold-tone setting. Rich colour for festive outfits.|3600|0|9|0
Mishal Heart Ring|Dainty heart ring with tiny crystals. A perfect small gift.|1700|0|24|0
Hania Cocktail Ring|Oversized statement stone for the bold. Adjustable band.|3900|4600|8|0
Esha Eternity Band|Full circle of crystals, no beginning and no end.|2900|0|14|1
Kiran Pearl Ring|A single round pearl on a slim gold band. Soft and timeless.|2300|0|17|0
Rida Adjustable Leaf Ring|Open leaf design that fits most fingers. Lightweight and pretty.|1400|1800|28|0
Mahnoor Sapphire Ring|Deep blue stone with a clean silver-tone finish.|3400|0|7|0
Bushra Vintage Signet|Engraved signet style with antique finish. Unisex and bold.|2800|0|11|0
Areeba Crown Ring|Tiny crown design set with crystals. For your inner queen.|2000|2400|19|0
Sehrish Cluster Ring|Cluster of small stones that sparkle from every angle.|2700|0|13|0
Tooba Minimal Band|Thin polished band, nothing extra. Stack it with anything.|1100|0|40|0
Alizeh Topaz Ring|Warm golden topaz-look stone, claw set.|3100|3700|10|0
Fatima Filigree Ring|Fine filigree work inspired by old Lahore jewellery.|2500|0|15|0
Warda Midi Set|Set of five tiny midi rings for knuckle stacking.|1900|2300|21|0
Komal Marquise Ring|Elegant marquise cut stone. Long, slender, flattering.|3300|0|9|0
""",
"Earrings": """
Jhumka Bahar Earrings|Traditional jhumkas with pearl drops and a lightweight feel.|3200|3800|18|1
Chandni Drop Earrings|Crystal drops that catch the light with every turn.|2700|0|3|0
Noor Stud Earrings|Tiny pearl studs, the perfect gift.|1500|0|30|0
Gul Hoop Earrings|Classic gold-tone hoops, medium size, lightweight.|1900|2300|26|1
Meerab Chandbali|Moon-shaped chandbali with pearl edge. Perfect with a saree.|4200|4900|9|1
Sitara Twist Hoops|Twisted hoops with a textured shine, comfortable for all day.|2100|0|22|0
Anum Pearl Dangle|Single pearl dangling from a gold-tone link.|2400|0|16|0
Rabia Shell Earrings|Shell-inspired earrings in warm gold, light as a feather.|1800|0|20|0
Sundas Crystal Studs|Brilliant crystal studs that go from office to wedding.|1600|1900|35|0
Hoorain Kundan Jhumka|Kundan-style jhumka with colourful stones and pearl beads.|4800|5600|6|0
Ujala Huggie Hoops|Small huggie hoops that sit snug on the ear. No pinching.|1700|0|28|0
Parisa Diamanté Studs|Square-cut sparkling studs. Small but unforgettable.|1900|0|23|0
Neha Ear Climbers|Climber design that follows the curve of your ear.|2500|2900|12|0
Laraib Tassel Earrings|Gold-tone tassel earrings with beautiful movement.|2300|0|14|0
Ghazal Rose Studs|Rose-gold studs with a soft pink stone.|1500|0|31|0
Mehwish Pearl Drops|Long pearl drops for elegant evenings.|2900|3400|11|0
Zunaira Statement Danglers|Bold, long danglers designed to turn heads.|3600|0|8|0
Aiza Mini Hoops|Mini hoops, everyday minimal, everyday pretty.|1300|0|38|0
Bilqis Antique Jhumki|Antique gold finish jhumki with fine detail work.|3400|4000|10|0
Rukhsar Geometric Earrings|Modern geometric shapes in gold-tone. For the trend-lover.|2200|0|17|0
""",
"Bracelets": """
Sitara Charm Bracelet|Stackable charm bracelet with star and moon details.|3500|4200|9|0
Gul Kangan Bangle Set|Set of four textured bangles in antique gold finish.|5200|0|7|1
Dilkash Tennis Bracelet|Line of sparkling stones all the way round. Classic and formal.|4600|5400|10|1
Aina Evil-Eye Bracelet|Adjustable bracelet with an evil-eye charm. Lucky and cute.|1500|0|32|0
Mehek Beaded Bracelet|Colourful beaded bracelet, stretch fit, easy to wear.|1200|1500|36|0
Naz Chain Bracelet|Fine gold-tone chain with a secure clasp.|1900|0|25|0
Roshni Kundan Bangles|Pair of kundan-style bangles for shaadi and Eid.|6400|7500|5|1
Zeenat Cuff Bracelet|Open cuff with an engraved pattern. Easy on, easy off.|2800|0|13|0
Ruhi Name-Tag Bracelet|Delicate bracelet with a small tag. Ask us to personalise.|2300|2700|15|0
Aashi Pearl Bracelet|Pearl bracelet with a gold-tone clasp, soft and feminine.|2900|0|12|0
Sabiha Stack Set|Three coordinated bracelets you can wear together.|3300|3900|14|0
Humaira Bangle Pair|Pair of slim polished bangles, comfortable to wear every day.|2600|0|18|0
Tahira Slider Bracelet|Adjustable slider closure so it fits every wrist.|1700|0|22|0
Aliya Infinity Bracelet|Infinity symbol charm on a delicate chain.|1800|2200|20|0
Kinza Glass Bangles|Set of sparkly glass-look bangles in festive colours.|1400|0|29|0
Nimra Leaf Bracelet|Little leaf charms along a slim chain. Light and airy.|2000|0|17|0
Saima Gold Kara|Bold gold-tone kara with a high shine finish.|3900|4500|8|0
Hira Twisted Bangle|Twisted rope design, a timeless shape.|2400|0|16|0
Falak Heart Bracelet|Heart charms on an adjustable chain. A sweet gift.|1900|0|24|0
Yusra Boho Bracelet|Mix of beads and charms for a relaxed, boho feel.|1600|1900|27|0
""",
"Sets": """
Meher Bridal Set|Necklace, earrings and tikka: a complete bridal set with kundan-style stones.|18500|21500|4|1
Pari Minimal Set|Dainty pendant and studs for daily wear.|3900|0|14|0
Dulhan Royal Set|Heavy bridal necklace, earrings, tikka and matha patti in antique gold.|32000|36000|3|1
Shehnaz Kundan Set|Classic kundan necklace with matching earrings and tikka.|15500|17900|5|1
Nikkah Pearl Set|Soft pearl necklace and earrings, graceful for nikkah day.|8800|9900|8|0
Mehndi Floral Set|Light floral set in bright colours, perfect for mehndi events.|4800|0|12|0
Barat Polki Set|Polki-style choker set with earrings, made for the barat.|21500|24500|3|0
Walima Emerald Set|Emerald-tone stones with a gold-tone finish for walima looks.|13800|0|5|0
Sanam Rose Set|Rose-gold pendant and earring set with soft pink stones.|4200|4900|15|0
Aroosa Choker Set|Choker with matching jhumkas. Pair with any colour.|9600|11000|7|0
Eid Chand Set|Crescent-themed necklace and earrings for Eid mornings.|5400|0|11|0
Zohra Layered Set|Layered necklace with matching studs.|6200|7200|9|0
Nazneen Jhumka Set|Short necklace with matching jhumkas, festive and light.|7400|0|8|0
Rukh Daily Set|Simple chain and studs, the easiest set for every day.|2900|3400|22|0
Gulnar Antique Set|Antique-finish necklace and earrings with fine detail.|11200|12900|6|0
Maira Crystal Set|Sparkling crystal necklace and earrings for parties.|6800|0|10|0
Sadaf Tikka Set|Necklace, earrings and a delicate maang tikka.|12400|14000|6|0
Amal Pearl Drop Set|Pearl drop necklace with matching earrings.|7200|8300|9|0
Shabnam Ring & Earring Set|Ring and earrings in one box, ready as a gift.|3600|0|13|0
Gift Box Duo Set|Pendant and earrings in a gift box with a note card.|4100|4800|17|0
""",
}

VARIANTS = ["&crop=focalpoint&fp-x=.3&fp-y=.35&fp-z=1.6", "&crop=focalpoint&fp-x=.7&fp-y=.65&fp-z=1.6",
            "&crop=focalpoint&fp-x=.65&fp-y=.3&fp-z=1.9", "&crop=focalpoint&fp-x=.35&fp-y=.7&fp-z=1.9"]


def build():
    """Return list of tuples: (name, category, description, price, old_price, stock, image_url, featured)."""
    out = []
    for cat, block in RAW.items():
        rows = [r.split("|") for r in block.strip().splitlines()]
        fixed_ids = {FIXED[r[0]] for r in rows if r[0] in FIXED}
        pool = [p for p in POOLS[cat] if p not in fixed_ids]
        n = 0
        for name, desc, price, old, stock, feat in rows:
            if name in FIXED:
                url = U.format(FIXED[name])
            else:
                pid = pool[n % len(pool)]
                url = U.format(pid) + (VARIANTS[(n // len(pool) - 1) % len(VARIANTS)] if n >= len(pool) else "")
                n += 1
            out.append((name, cat, desc, int(price), int(old) or None, int(stock), url, int(feat)))
    return out


CATALOG = build()
