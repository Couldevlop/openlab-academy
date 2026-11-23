"""Page publique /confirmer-inscription : le clic explicite qui confirme une demande.

**Pourquoi une page, et non le lien du courriel appelant directement la route.** Un client de
messagerie précharge les liens qu'il reçoit, et un antivirus de passerelle les ouvre pour les
inspecter. Un lien qui confirmerait au simple chargement serait donc consommé avant que la personne
ne l'ait vu, et son compte naîtrait d'un robot — ou, pire, le jeton serait brûlé pour rien.

La page ne fait donc rien d'elle-même : elle affiche un bouton, et c'est le bouton qui poste. Le
chargement est une lecture pure, et le jeton n'est pas même vérifié ici — vérifier dirait, par la
différence entre deux pages, quels jetons existent.
"""
import frappe

no_cache = 1

LONGUEUR_MAXIMALE_DU_JETON = 128


def get_context(context) -> None:
    context.no_cache = 1
    # Le jeton n'est pas interprété ici : il est seulement reposté. Il est borné en longueur, et le
    # gabarit l'échappe (`| e`), l'autoéchappement de Frappe étant désactivé sur ce site.
    jeton = frappe.form_dict.get("j") or ""
    context.jeton = jeton[:LONGUEUR_MAXIMALE_DU_JETON] if isinstance(jeton, str) else ""
    context.lien_catalogue = "/parcours"
    context.metatags = {"title": "Confirmer mon inscription", "noindex": True}
