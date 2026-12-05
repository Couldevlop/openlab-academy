"""Adaptateur Frappe des contenus d'un parcours : parcours d'une leçon ou d'une évaluation, et conditions SQL qui
retirent des listes les contenus des parcours donnés (noms toujours échappés)."""
import frappe


def cours_de_la_lecon(lecon) -> str | None:
    return frappe.db.get_value("Course Lesson", lecon, "course") if isinstance(lecon, str) and lecon else None


def lecon_numerotee(cours: str, chapitre: int, lecon: int) -> str | None:
    """Le nom de la leçon derrière les numéros de l'adresse, ou None si le couple ne désigne rien.

    Le LMS refait ce chemin dans `mark_lesson_progress` sans le rendre : on le refait ici pour
    savoir de quelle séance on parle **avant** de le laisser écrire."""
    chapitre_id = frappe.db.get_value("Chapter Reference", {"parent": cours, "idx": chapitre}, "chapter")
    if not chapitre_id:
        return None
    return frappe.db.get_value("Lesson Reference", {"parent": chapitre_id, "idx": lecon}, "lesson")


def seances_ordonnees(cours: str) -> tuple[tuple[str, str], ...]:
    """Les séances du parcours dans l'ordre, chacune en (adresse, nom).

    L'adresse est celle que le LMS met dans l'URL : « 2-1 » pour la première leçon du deuxième
    chapitre. On la reconstruit depuis les `idx`, qui sont exactement ce que le routeur relit.

    Deux requêtes et un tri en mémoire, plutôt qu'une jointure : la table des chapitres d'un
    parcours tient en quelques dizaines de lignes, et le tri explicite se relit.
    """
    chapitres = frappe.get_all("Chapter Reference", {"parent": cours}, ["chapter", "idx"],
                               order_by="idx")
    ordre = []
    for chapitre in chapitres:
        for lecon in frappe.get_all("Lesson Reference", {"parent": chapitre.chapter},
                                    ["lesson", "idx"], order_by="idx"):
            ordre.append((f"{chapitre.idx}-{lecon.idx}", lecon.lesson))
    return tuple(ordre)


def cours_de_l_evaluation(doctype: str, nom: str) -> set[str]:
    """Parcours qui portent l'évaluation : son champ `course`, la leçon d'un quiz, les leçons qui la placent."""
    lecons = set(frappe.get_all("LMS Lesson Assessment", {"assessment_type": doctype, "assessment_name": nom},
                                pluck="parent"))
    champs = [c for c in ("course", "lesson") if frappe.get_meta(doctype).has_field(c)]
    valeurs = frappe.db.get_value(doctype, nom, champs, as_dict=True) if champs else None
    cours = {valeurs.get("course")} if valeurs else set()
    if valeurs and valeurs.get("lesson"):
        lecons.add(valeurs.lesson)
    if lecons:
        cours |= set(frappe.get_all("Course Lesson", {"name": ["in", list(lecons)]}, pluck="course"))
    return {c for c in cours if c}


def references_avouees(file_url: str) -> list[tuple[str, bool, str]]:
    """Références avouées du fichier privé (leçon, réservée aux instructeurs, parcours), avec le même repérage et le
    même aveu que le service des médias du LMS. Vide si aucune leçon avouée ne le cite."""
    from lms.lms.doctype.course_lesson import course_lesson

    references = course_lesson._resolve_lesson_references(file_url)
    avouees = course_lesson._references_vouched_by_owner(references) if references else []
    if not avouees:
        return []
    cours = dict(frappe.get_all("Course Lesson", {"name": ["in", list({lecon for lecon, _ in avouees})]},
                                ["name", "course"], as_list=True))
    return [(lecon, reservee, cours[lecon]) for lecon, reservee in avouees if cours.get(lecon)]


def _liste(cours: tuple[str, ...]) -> str:
    return ", ".join(frappe.db.escape(c) for c in cours)


def condition_lecons(cours: tuple[str, ...]) -> str:
    return f"ifnull(`tabCourse Lesson`.course, '') not in ({_liste(cours)})" if cours else ""


def condition_chapitres(cours: tuple[str, ...]) -> str:
    return f"ifnull(`tabCourse Chapter`.course, '') not in ({_liste(cours)})" if cours else ""


def condition_evaluations(doctype: str, cours: tuple[str, ...], champ_cours: bool, champ_lecon: bool) -> str:
    if not cours:
        return ""
    liste = _liste(cours)
    conditions = [
        f"`tab{doctype}`.name not in (select la.assessment_name from `tabLMS Lesson Assessment` la"
        f" inner join `tabCourse Lesson` cl on cl.name = la.parent"
        f" where la.assessment_type = {frappe.db.escape(doctype)} and cl.course in ({liste}))"]
    if champ_cours:
        conditions.append(f"ifnull(`tab{doctype}`.course, '') not in ({liste})")
    if champ_lecon:
        conditions.append(f"ifnull(`tab{doctype}`.lesson, '') not in"
                          f" (select cl.name from `tabCourse Lesson` cl where cl.course in ({liste}))")
    return " and ".join(conditions)
