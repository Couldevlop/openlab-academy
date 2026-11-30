"""Aide commune aux suites de test qui éprouvent autre chose que la visibilité."""
from contextlib import contextmanager
from unittest import mock

from openlab_academy.domain.lancement import PhaseLancement
from openlab_academy.entrypoints import lancement, lms
from openlab_academy.infrastructure import reglages_source_frappe
from openlab_academy.infrastructure.visibilite_frappe import SourceVisibiliteFrappe


def sans_phase_de_lancement(test):
    """Ces suites éprouvent le blocage pour paiement : la phase de lancement du site (qui cacherait leurs parcours
    de test) est décochée le temps du test ; la visibilité a sa propre suite. Les refus et la source retenus pour la
    requête (cache de `lms`) sont oubliés avant et après : un refus calculé par un test précédent ne doit pas rester."""
    lms.vider_cache()
    test.addCleanup(lms.vider_cache)
    patch = mock.patch.object(reglages_source_frappe, "phase_lancement", return_value=PhaseLancement(False))
    patch.start()
    test.addCleanup(patch.stop)


def sans_parcours_limites(test):
    """Un site installé porte des parcours limités à leur cohorte — ceux de la filière de lancement. Ils sont
    refusés à qui n'y est pas inscrit, que la phase de lancement soit cochée ou non : décocher la phase ne suffit
    donc pas à rendre un site « sans rien de refusé ». Les suites qui éprouvent autre chose (le blocage pour
    paiement, le passe-plat du catalogue) vident la liste le temps du test. Sans cela elles tenaient sur un site
    vierge et tombaient dès que le catalogue était semé, ce qui est l'état de tout site réel."""
    lms.vider_cache()
    test.addCleanup(lms.vider_cache)
    patch = mock.patch.object(SourceVisibiliteFrappe, "cours_limites", return_value=frozenset())
    patch.start()
    test.addCleanup(patch.stop)


@contextmanager
def inscription_libre():
    """Préparation de données seulement (jamais autour d'une assertion de refus) : l'inscription d'un test se fait
    sans refus (parcours fermé ou caché) ni rattachement à la cohorte-fenêtre ; ces comportements ont leur suite."""
    with mock.patch.object(lms, "refuser_inscription"), mock.patch.object(lancement, "rejoindre_cohorte"):
        yield
