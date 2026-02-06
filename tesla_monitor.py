#!/usr/bin/env python3
"""
Tesla Model 3 Used Inventory Monitor (France)

Surveille les nouvelles annonces de Tesla Model 3 d'occasion certifiée
sur le site Tesla France et envoie une notification par email.

Usage:
    # Lancer une vérification unique :
    python3 tesla_monitor.py

    # Lancer en mode surveillance continue (toutes les 5 minutes) :
    python3 tesla_monitor.py --watch

    # Avec notification email (Gmail) :
    python3 tesla_monitor.py --watch --email votre@email.com

    # Personnaliser l'intervalle (en secondes) :
    python3 tesla_monitor.py --watch --interval 120

    # Configurer les paramètres SMTP (défaut: Gmail) :
    python3 tesla_monitor.py --watch --email votre@email.com \\
        --smtp-host smtp.gmail.com --smtp-port 587 \\
        --smtp-user votre@gmail.com --smtp-password "mot_de_passe_app"

    # Utiliser des variables d'environnement pour les identifiants :
    export SMTP_USER="votre@gmail.com"
    export SMTP_PASSWORD="mot_de_passe_application"
    python3 tesla_monitor.py --watch --email votre@email.com
"""

import argparse
import json
import hashlib
import logging
import os
import smtplib
import sys
import time
import urllib.request
import urllib.parse
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

TESLA_API_URL = "https://www.tesla.com/inventory/api/v4/inventory-results"

QUERY_PARAMS = {
    "query": {
        "model": "m3",
        "condition": "used",
        "arrangeby": "plh",
        "zip": "40500",
        "range": 0,
        "market": "FR",
        "language": "fr",
        "super_region": "north america",
        "order": "price",
        "size": 50,
        "offset": 0,
        "outside_offset": 0,
        "outside_size": 50,
    }
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://www.tesla.com/fr_FR/inventory/used/m3",
}

DATA_FILE = Path(__file__).parent / "tesla_seen_listings.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("tesla_monitor")

# ---------------------------------------------------------------------------
# Data persistence
# ---------------------------------------------------------------------------


def load_seen_listings() -> dict:
    """Load previously seen listing VINs from disk."""
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_seen_listings(seen: dict) -> None:
    """Save seen listing VINs to disk."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(seen, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Tesla API
# ---------------------------------------------------------------------------


def fetch_inventory() -> list[dict]:
    """Fetch current Tesla Model 3 used inventory for France."""
    query_json = json.dumps(QUERY_PARAMS)
    url = f"{TESLA_API_URL}?query={urllib.parse.quote(query_json)}"

    req = urllib.request.Request(url, headers=HEADERS)

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        log.error("Erreur HTTP %d lors de la requête Tesla API", e.code)
        if e.code == 403:
            log.error(
                "Accès refusé (403). Tesla bloque peut-être les requêtes. "
                "Essayez plus tard ou changez votre IP."
            )
        return []
    except urllib.error.URLError as e:
        log.error("Erreur réseau: %s", e.reason)
        return []

    results = data.get("results", [])
    log.info("Récupération réussie: %d annonce(s) trouvée(s)", len(results))
    return results


def parse_listing(item: dict) -> dict:
    """Extract relevant fields from a Tesla inventory item."""
    vin = item.get("VIN", "N/A")
    year = item.get("Year", "N/A")
    trim = item.get("TrimName", item.get("TRIM", ["N/A"]))
    if isinstance(trim, list):
        trim = trim[0] if trim else "N/A"

    # Price: Tesla uses different fields
    price = item.get("Price", item.get("PurchasePrice", "N/A"))
    # Sometimes price is in a nested structure
    if isinstance(price, dict):
        price = price.get("value", "N/A")

    odometer = item.get("Odometer", "N/A")
    odometer_type = item.get("OdometerType", "km")

    paint = item.get("PAINT", ["N/A"])
    if isinstance(paint, list):
        paint = paint[0] if paint else "N/A"

    interior = item.get("INTERIOR", ["N/A"])
    if isinstance(interior, list):
        interior = interior[0] if interior else "N/A"

    autopilot = item.get("AutopilotType", item.get("AUTOPILOT", "N/A"))
    if isinstance(autopilot, list):
        autopilot = ", ".join(autopilot) if autopilot else "N/A"

    city = item.get("City", "N/A")
    title_status = item.get("TitleStatus", "N/A")

    # Build Tesla listing URL
    listing_url = f"https://www.tesla.com/fr_FR/m3/order/{vin}"

    return {
        "vin": vin,
        "year": year,
        "trim": trim,
        "price": price,
        "odometer": odometer,
        "odometer_type": odometer_type,
        "paint": paint,
        "interior": interior,
        "autopilot": autopilot,
        "city": city,
        "title_status": title_status,
        "url": listing_url,
    }


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

PAINT_NAMES = {
    "PPSW": "Blanc Nacré",
    "PMSS": "Gris Argent",
    "PPSB": "Noir Solide",
    "PMNG": "Gris Nuit",
    "PR01": "Rouge Multi-couches",
    "PBSB": "Noir Solide",
    "PPMR": "Rouge Multi-couches",
    "PBCW": "Blanc Solide",
    "PMBL": "Bleu",
    "MSM": "Gris Minuit Argent",
    "DPB": "Bleu Foncé",
}

INTERIOR_NAMES = {
    "PREMIUM_WHITE": "Blanc Premium",
    "PREMIUM_BLACK": "Noir Premium",
    "BLACK": "Noir",
    "WHITE": "Blanc",
}


def format_listing(listing: dict) -> str:
    """Format a listing for console display."""
    paint_label = PAINT_NAMES.get(listing["paint"], listing["paint"])
    interior_label = INTERIOR_NAMES.get(listing["interior"], listing["interior"])

    price_str = f"{listing['price']:,}".replace(",", " ") if isinstance(listing["price"], (int, float)) else str(listing["price"])
    odo_str = f"{listing['odometer']:,}".replace(",", " ") if isinstance(listing["odometer"], (int, float)) else str(listing["odometer"])

    lines = [
        f"  Modèle     : Tesla Model 3 {listing['trim']} ({listing['year']})",
        f"  Prix       : {price_str} €",
        f"  Kilométrage: {odo_str} {listing['odometer_type']}",
        f"  Couleur    : {paint_label}",
        f"  Intérieur  : {interior_label}",
        f"  Autopilot  : {listing['autopilot']}",
        f"  Ville      : {listing['city']}",
        f"  VIN        : {listing['vin']}",
        f"  Lien       : {listing['url']}",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Notifications
# ---------------------------------------------------------------------------


def send_email_notification(
    new_listings: list[dict],
    recipient: str,
    smtp_host: str = "smtp.gmail.com",
    smtp_port: int = 587,
    smtp_user: str | None = None,
    smtp_password: str | None = None,
) -> None:
    """Send email notification for new Tesla listings."""
    smtp_user = smtp_user or os.environ.get("SMTP_USER", "")
    smtp_password = smtp_password or os.environ.get("SMTP_PASSWORD", "")

    if not smtp_user or not smtp_password:
        log.warning(
            "Identifiants SMTP manquants. Définissez SMTP_USER et SMTP_PASSWORD "
            "ou utilisez --smtp-user et --smtp-password."
        )
        return

    count = len(new_listings)
    subject = f"🚗 {count} nouvelle(s) Tesla Model 3 d'occasion !"

    # Build HTML body
    html_parts = [
        "<html><body>",
        f"<h2>{count} nouvelle(s) annonce(s) Tesla Model 3 d'occasion certifiée</h2>",
        f"<p>Détectée(s) le {datetime.now().strftime('%d/%m/%Y à %H:%M')}</p>",
        "<hr>",
    ]

    for listing in new_listings:
        paint_label = PAINT_NAMES.get(listing["paint"], listing["paint"])
        price_str = f"{listing['price']:,}".replace(",", " ") if isinstance(listing["price"], (int, float)) else str(listing["price"])
        odo_str = f"{listing['odometer']:,}".replace(",", " ") if isinstance(listing["odometer"], (int, float)) else str(listing["odometer"])

        html_parts.append(f"""
        <div style="margin: 15px 0; padding: 15px; border: 1px solid #ddd; border-radius: 8px;">
            <h3>Tesla Model 3 {listing['trim']} ({listing['year']})</h3>
            <table>
                <tr><td><strong>Prix:</strong></td><td>{price_str} €</td></tr>
                <tr><td><strong>Kilométrage:</strong></td><td>{odo_str} {listing['odometer_type']}</td></tr>
                <tr><td><strong>Couleur:</strong></td><td>{paint_label}</td></tr>
                <tr><td><strong>Ville:</strong></td><td>{listing['city']}</td></tr>
                <tr><td><strong>VIN:</strong></td><td>{listing['vin']}</td></tr>
            </table>
            <p><a href="{listing['url']}" style="color: #e82127;">Voir l'annonce sur Tesla.com</a></p>
        </div>
        """)

    html_parts.append("</body></html>")
    html_body = "\n".join(html_parts)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = recipient
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, recipient, msg.as_string())
        log.info("Email envoyé à %s", recipient)
    except Exception as e:
        log.error("Échec de l'envoi de l'email: %s", e)


# ---------------------------------------------------------------------------
# Main logic
# ---------------------------------------------------------------------------


def check_inventory(email: str | None = None, smtp_config: dict | None = None) -> list[dict]:
    """
    Check Tesla inventory and return new listings.
    Also prints all current listings and highlights new ones.
    """
    seen = load_seen_listings()
    inventory = fetch_inventory()

    if not inventory:
        log.warning("Aucune annonce trouvée ou erreur lors de la récupération.")
        return []

    all_listings = [parse_listing(item) for item in inventory]
    new_listings = [l for l in all_listings if l["vin"] not in seen]

    # Print all current listings
    print("\n" + "=" * 60)
    print(f"  TESLA MODEL 3 OCCASION - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"  {len(all_listings)} annonce(s) au total, {len(new_listings)} nouvelle(s)")
    print("=" * 60)

    for listing in all_listings:
        is_new = listing["vin"] not in seen
        marker = " ⭐ NOUVELLE" if is_new else ""
        print(f"\n{'─' * 50}{marker}")
        print(format_listing(listing))

    print(f"\n{'─' * 50}\n")

    # Send email if new listings found
    if new_listings and email:
        config = smtp_config or {}
        send_email_notification(new_listings, email, **config)

    # Update seen listings
    for listing in all_listings:
        seen[listing["vin"]] = {
            "first_seen": seen.get(listing["vin"], {}).get(
                "first_seen", datetime.now().isoformat()
            ),
            "last_seen": datetime.now().isoformat(),
            "year": listing["year"],
            "price": listing["price"],
            "odometer": listing["odometer"],
            "trim": listing["trim"],
        }

    save_seen_listings(seen)
    return new_listings


def watch_mode(interval: int, email: str | None = None, smtp_config: dict | None = None) -> None:
    """Run in continuous watch mode."""
    log.info(
        "Mode surveillance activé. Vérification toutes les %d secondes. "
        "Ctrl+C pour arrêter.",
        interval,
    )

    while True:
        try:
            new = check_inventory(email=email, smtp_config=smtp_config)
            if new:
                log.info(
                    "%d nouvelle(s) annonce(s) détectée(s) !",
                    len(new),
                )
            else:
                log.info("Aucune nouvelle annonce.")
        except KeyboardInterrupt:
            raise
        except Exception as e:
            log.error("Erreur lors de la vérification: %s", e)

        try:
            log.info("Prochaine vérification dans %d secondes...", interval)
            time.sleep(interval)
        except KeyboardInterrupt:
            log.info("Arrêt du monitoring.")
            break


def main():
    parser = argparse.ArgumentParser(
        description="Surveille les annonces Tesla Model 3 d'occasion certifiée en France.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--watch", "-w",
        action="store_true",
        help="Mode surveillance continue",
    )
    parser.add_argument(
        "--interval", "-i",
        type=int,
        default=300,
        help="Intervalle entre les vérifications en secondes (défaut: 300 = 5 min)",
    )
    parser.add_argument(
        "--email", "-e",
        type=str,
        default=None,
        help="Adresse email pour recevoir les notifications",
    )
    parser.add_argument(
        "--smtp-host",
        type=str,
        default="smtp.gmail.com",
        help="Serveur SMTP (défaut: smtp.gmail.com)",
    )
    parser.add_argument(
        "--smtp-port",
        type=int,
        default=587,
        help="Port SMTP (défaut: 587)",
    )
    parser.add_argument(
        "--smtp-user",
        type=str,
        default=None,
        help="Utilisateur SMTP (ou variable SMTP_USER)",
    )
    parser.add_argument(
        "--smtp-password",
        type=str,
        default=None,
        help="Mot de passe SMTP (ou variable SMTP_PASSWORD)",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Réinitialiser la liste des annonces déjà vues",
    )

    args = parser.parse_args()

    if args.reset:
        if DATA_FILE.exists():
            DATA_FILE.unlink()
            log.info("Historique réinitialisé.")
        else:
            log.info("Aucun historique à réinitialiser.")
        return

    smtp_config = {}
    if args.smtp_host != "smtp.gmail.com":
        smtp_config["smtp_host"] = args.smtp_host
    if args.smtp_port != 587:
        smtp_config["smtp_port"] = args.smtp_port
    if args.smtp_user:
        smtp_config["smtp_user"] = args.smtp_user
    if args.smtp_password:
        smtp_config["smtp_password"] = args.smtp_password

    if args.watch:
        watch_mode(
            interval=args.interval,
            email=args.email,
            smtp_config=smtp_config if smtp_config else None,
        )
    else:
        check_inventory(
            email=args.email,
            smtp_config=smtp_config if smtp_config else None,
        )


if __name__ == "__main__":
    main()
