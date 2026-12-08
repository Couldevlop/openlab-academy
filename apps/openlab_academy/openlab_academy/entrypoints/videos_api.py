"""API de l'écran des vidéos : l'inventaire, et le dépôt d'un film à sa place.

Réservé à l'administrateur et au gestionnaire de contenu, vérifié ici, côté serveur, avant toute
lecture — la barre de navigation n'est pas un contrôle d'accès (OWASP A01).

Le dossier des vidéos est servi publiquement, sans session. Trois choses en découlent, et aucune
n'est négociable :

* **le chemin ne vient jamais du client**. L'écran envoie un parcours et une séance ; le domaine en
  déduit le nom du fichier, et c'est celui-là qui est écrit. Un nom de fichier venu du navigateur
  n'est pas lu, même pas pour son extension ;
* **le contenu est jugé sur ses octets** : un MP4 porte « ftyp » dans son en-tête. Accepter sur
  l'extension laisserait déposer du HTML, qui s'exécuterait sur notre domaine (OWASP A03) ;
* **la taille est bornée** à ce que le serveur web accepte, et le refus le dit en clair plutôt que
  de laisser le navigateur afficher une erreur 413 muette.
"""
import frappe
from frappe.rate_limiter import rate_limit

from openlab_academy.domain.videos import VideoRefusee, refuser_si_ce_n_est_pas_une_video
from openlab_academy.infrastructure import inventaire_videos_frappe, videos_frappe

HEURE = 3600
LIMITE_DEPOTS = 60  # dépôts par heure et par adresse : un opérateur en pose quelques-uns, pas mille
ROLES = frozenset({"System Manager"})


def _reserve() -> None:
    if frappe.session.user == "Guest" or not ROLES & set(frappe.get_roles(frappe.session.user)):
        frappe.throw("Accès réservé à l'administrateur.", frappe.PermissionError)


@frappe.whitelist(methods=["GET"])
def inventaire() -> list[dict]:
    """Tous les parcours livrés, chacun avec l'état de chacune de ses vidéos."""
    _reserve()
    return inventaire_videos_frappe.inventaire()


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=LIMITE_DEPOTS, seconds=HEURE)
def deposer(dossier: str, seance: str = "") -> dict:
    """Dépose le fichier envoyé pour cette séance, et le fait jouer par sa leçon."""
    _reserve()
    fichiers = getattr(frappe.request, "files", None) or {}
    envoi = fichiers.get("fichier")
    if envoi is None:
        frappe.throw("Aucun fichier reçu.", frappe.ValidationError)
    contenu = envoi.stream.read() if hasattr(envoi, "stream") else envoi.read()
    try:
        refuser_si_ce_n_est_pas_une_video(contenu)
        return inventaire_videos_frappe.deposer_et_poser(str(dossier), str(seance), contenu)
    except VideoRefusee as refus:
        frappe.throw(str(refus), frappe.ValidationError)
    except videos_frappe.VideoAbsente as refus:
        frappe.throw(str(refus), frappe.ValidationError)
