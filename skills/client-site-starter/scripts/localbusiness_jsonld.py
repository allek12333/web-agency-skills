#!/usr/bin/env python3
"""Make LocalBusiness JSON-LD (schema.org) for a client site.

Paste the output into the site's <head> inside
<script type="application/ld+json"> ... </script>. Anything you leave out is
filled with a clear [PLACEHOLDER] so it is easy to spot before launch.

Examples:
  python3 localbusiness_jsonld.py --name "Bruno's Painting" --type HousePainter \\
      --city Wimauma --state FL --phone "+1-813-555-0100" --url https://example.com
  python3 localbusiness_jsonld.py --name "Fat Raccoon" --type Restaurant --city Palmetto --state FL \\
      --hours "Mo-Fr 11:00-20:00" --hours "Sa 12:00-21:00" --rating 4.9 --reviews 87
  python3 localbusiness_jsonld.py --list-types
"""
import argparse
import json

TYPES = ["LocalBusiness", "Plumber", "Electrician", "RoofingContractor", "HousePainter", "HVACBusiness",
         "GeneralContractor", "Locksmith", "MovingCompany", "AutoRepair", "AutoDealer", "BarberShop",
         "HairSalon", "BeautySalon", "NailSalon", "Restaurant", "CafeOrCoffeeShop", "FoodEstablishment",
         "DryCleaningOrLaundry", "HomeAndConstructionBusiness", "ProfessionalService", "Store",
         "AutoRental", "LandscapingBusiness" ]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", help="business name")
    ap.add_argument("--type", default="LocalBusiness", help="schema.org type, e.g. Plumber (see --list-types)")
    ap.add_argument("--url", help="site address")
    ap.add_argument("--phone", help="phone in +1-XXX-XXX-XXXX form")
    ap.add_argument("--email")
    ap.add_argument("--street")
    ap.add_argument("--city")
    ap.add_argument("--state", help="two-letter state, e.g. FL")
    ap.add_argument("--zip")
    ap.add_argument("--country", default="US")
    ap.add_argument("--area", action="append", default=[], help="a city served (repeat for each)")
    ap.add_argument("--hours", action="append", default=[], help='opening hours like "Mo-Fr 08:00-17:00" (repeat)')
    ap.add_argument("--rating", type=float, help="average Google rating, only if real")
    ap.add_argument("--reviews", type=int, help="review count, only if real")
    ap.add_argument("--image", help="logo or hero image URL")
    ap.add_argument("--price", help='price range like "$$"')
    ap.add_argument("--same-as", action="append", default=[], help="social or Google profile URL (repeat)")
    ap.add_argument("--list-types", action="store_true", help="list common business types and exit")
    args = ap.parse_args()

    if args.list_types:
        print("\n".join(TYPES))
        return

    ph = lambda v, label: v if v else f"[{label}]"  # noqa: E731
    data = {
        "@context": "https://schema.org",
        "@type": args.type,
        "name": ph(args.name, "BUSINESS NAME"),
        "url": ph(args.url, "SITE URL"),
        "telephone": ph(args.phone, "PHONE"),
        "image": ph(args.image, "IMAGE URL"),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": ph(args.street, "STREET"),
            "addressLocality": ph(args.city, "CITY"),
            "addressRegion": ph(args.state, "STATE"),
            "postalCode": ph(args.zip, "ZIP"),
            "addressCountry": args.country,
        },
    }
    if not args.street:
        # Service-area businesses often hide the street; keep city/state only.
        del data["address"]["streetAddress"]
    if args.email:
        data["email"] = args.email
    if args.area:
        data["areaServed"] = [{"@type": "City", "name": a} for a in args.area]
    if args.hours:
        data["openingHours"] = args.hours
    if args.price:
        data["priceRange"] = args.price
    if args.same_as:
        data["sameAs"] = args.same_as
    if args.rating and args.reviews:
        data["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": args.rating, "reviewCount": args.reviews}
    print('<script type="application/ld+json">')
    print(json.dumps(data, indent=2, ensure_ascii=False))
    print("</script>")
    left = [k for k, v in [("name", args.name), ("url", args.url), ("phone", args.phone), ("image", args.image),
                           ("city", args.city), ("state", args.state), ("zip", args.zip)] if not v]
    if left:
        import sys
        print(f"\nStill placeholders: {', '.join(left)}", file=sys.stderr)


if __name__ == "__main__":
    main()
