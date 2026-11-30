"""Sites existants : le parcours « IA agentique » d'un bloc quitte le catalogue, la filière le remplace.

Les mêmes dix-huit séances étaient offertes deux fois : « IA agentique » (19 leçons, d'un bloc) à côté
de « Parcours Agents IA » (22 séances en quatre parties). Le découpage avait bien pris le premier pour
source, mais son fichier était resté dans le dossier semé. Il vit désormais dans `data/parcours/sources/`,
que le semis ne lit pas — ce qui suffit pour une installation neuve, et ne change rien à un site déjà
installé : **le semis crée et met à jour, il ne retire jamais.** D'où ce patch.

Quatre gestes, et aucun n'est destructeur :

1. le parcours d'un bloc passe à `published = 0`. Ses leçons, ses quiz et les inscriptions déjà prises
   restent en base, et un `1` le ramènerait ;
2. la phase de lancement expose les quatre parties au lieu de lui. Sans cela elle les cacherait toutes,
   puisqu'elle cache tout ce qu'elle n'énumère pas, et la filière deviendrait invisible ;
3. le parcours pilote devient la partie I, faute de quoi `cohorte.ouvrir_pilote` chercherait un titre
   absent du dossier semé et lèverait « introuvable » ;
4. une cohorte s'ouvre sur la partie I si elle n'en a pas. Les trois autres restent fermées : chaque
   partie s'ouvre à son tour, et une partie II ouverte d'avance annoncerait une session sans contenu.

`preparer_lancement` ne pouvait pas s'en charger : il se garde derrière `lancement_initialise`, qui vaut
déjà 1 sur un site installé, et ce drapeau protège le choix de l'administrateur. Ce patch ne touche donc
ni le drapeau ni les réglages qu'il protège, hors les deux lignes ci dessus.
"""
import frappe

from openlab_academy.domain.reglages import TITRES_LANCEMENT
from openlab_academy.infrastructure.reglages_source_frappe import DOCTYPE as REGLAGES

TITRE_BLOC = "IA agentique : comprendre, concevoir et maîtriser les agents IA"


def execute():
    if not frappe.db.exists("DocType", "LMS Course"):
        return
    bloc = frappe.db.get_value("LMS Course", {"title": TITRE_BLOC})
    parties = [n for n in (frappe.db.get_value("LMS Course", {"title": t})
                           for t in TITRES_LANCEMENT) if n]
    if not parties:
        # La filière n'est pas encore semée : rien à remplacer, et dépublier le bloc priverait le
        # site de son seul parcours d'IA. Le patch repassera après le semis.
        return

    if bloc:
        frappe.db.set_value("LMS Course", bloc, "published", 0, update_modified=False)

    if frappe.db.exists("DocType", REGLAGES):
        doc = frappe.get_single(REGLAGES)
        if doc.parcours_pilote == TITRE_BLOC:
            doc.parcours_pilote = TITRES_LANCEMENT[0]
        exposes = {ligne.cours for ligne in (doc.get("parcours_lancement") or [])}
        if not exposes or exposes <= {bloc}:
            doc.set("parcours_lancement", [{"cours": n} for n in parties])
        doc.save(ignore_permissions=True)

    _ouvrir_la_premiere(parties[0])


def _ouvrir_la_premiere(partie: str) -> None:
    """La cohorte de la partie I, si aucune ne la porte déjà. Les trois autres s'ouvriront à leur tour."""
    lots = frappe.get_all("Batch Course", {"course": partie, "parenttype": "LMS Batch"},
                          pluck="parent")
    if lots:
        return
    from openlab_academy.entrypoints import cohorte
    try:
        cohorte.ouvrir_pilote(commit=False)
    except Exception:
        # Une cohorte manquante n'empêche pas la migration d'aboutir : le reste est déjà juste, et
        # l'administration peut l'ouvrir depuis l'écran des cohortes. La taire serait pire.
        frappe.log_error(title="Ouverture de la cohorte pilote",
                         message=f"la partie « {partie} » reste sans cohorte")
