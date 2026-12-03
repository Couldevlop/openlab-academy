/**
 * Le pictogramme de l'academie, recopie **tel quel** depuis la charte.
 *
 * Pourquoi une copie, et pourquoi une chaine : le dossier de la seance est servi comme dossier public du
 * rendu (`--public-dir`), et `habiller.py` n'y ajoute rien qui n'ait a y etre. Un logo depose a cote de la
 * video serait donc livre avec elle ; un logo range dans `habillage/public/` ne serait pas resolu. Il vit
 * dans la composition, et nulle part ailleurs.
 *
 * `tests/test_montage.py` confronte cette chaine au fichier de la charte : une copie qui derive se voit a
 * l'image, jamais dans une chaine verte. Ne pas la retoucher a la main — relancer le script qui l'ecrit.
 */
export const PICTOGRAMME = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 1400" width="1400" height="1400" role="img" aria-label="OpenLab Academy">
  <title>OpenLab Academy</title>
  <g transform="translate(80 108)">
    <path d="M 150 24 L 158 46 Q 445 98 573 350 Q 478 62 150 24 Z" fill="#FFFFFF"/>
    <path d="M 1050 24 L 1042 46 Q 755 98 627 350 Q 722 62 1050 24 Z" fill="#FFFFFF"/>
    <path d="M 98 141 L 104 163 Q 415 186 561 356 Q 410 146 98 141 Z" fill="#FFFFFF"/>
    <path d="M 1102 141 L 1096 163 Q 785 186 639 356 Q 790 146 1102 141 Z" fill="#FFFFFF"/>
    <path d="M 80 208 Q 345 212 578 352 L 578 1182 Q 345 1000 118 968 Z" fill="#FFFFFF"/>
    <path d="M 113 241 Q 340 246 551 372 L 551 1146 Q 345 990 148 940 Z" fill="none" stroke="#001E48" stroke-width="11" stroke-linejoin="round"/>
    <polyline points="128,322 306,322" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="327" cy="322" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="128,428 250,428 286,391 434,391" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="455" cy="391" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="128,462 205,462 245,493 387,493" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="408" cy="493" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="128,605 250,605 286,568 431,568" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="452" cy="568" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="128,660 210,660 245,627 387,627" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="408" cy="627" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="155,732 281,732" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="302" cy="732" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="268,795 419,795" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="440" cy="795" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <path d="M 1120 208 Q 855 212 622 352 L 622 1182 Q 855 1000 1082 968 Z" fill="#FFFFFF"/>
    <path d="M 1087 241 Q 860 246 649 372 L 649 1146 Q 855 990 1052 940 Z" fill="none" stroke="#001E48" stroke-width="11" stroke-linejoin="round"/>
    <polyline points="1072,322 894,322" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="873" cy="322" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="1072,428 950,428 914,391 766,391" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="745" cy="391" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="1072,462 995,462 955,493 813,493" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="792" cy="493" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="1072,605 950,605 914,568 769,568" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="748" cy="568" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="1072,660 990,660 955,627 813,627" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="792" cy="627" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="1045,732 919,732" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="898" cy="732" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <polyline points="932,795 781,795" fill="none" stroke="#001E48" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="760" cy="795" r="17" fill="#FFFFFF" stroke="#001E48" stroke-width="9"/>
    <path d="M 75 465 C 0 645 205 884 600 916 C 1010 948 1385 650 1122 236 C 1300 590 985 868 600 878 C 248 886 58 702 75 465 Z" fill="#001E48" stroke="#001E48" stroke-width="16" stroke-linejoin="round"/>
    <path d="M 75 465 C 0 645 205 884 600 916 C 1010 948 1385 650 1122 236 C 1300 590 985 868 600 878 C 248 886 58 702 75 465 Z" fill="#FFFFFF"/>
  </g>
</svg>`;

/**
 * Le meme pictogramme, **en couleurs**, recopie tel quel depuis la charte.
 *
 * Il ne sert pas au meme endroit que le monochrome blanc. Le blanc se pose sur le marine du plateau ; le
 * couleur se pose dans l'image, sur le mur clair laisse libre a gauche de l'orateur. Sur ce blanc, un
 * logo blanc serait invisible et un logo marine ferait une tache morte.
 *
 * Meme regle que pour le monochrome : copie confrontee au fichier de la charte par
 * `tests/test_montage.py`, et jamais retouchee a la main.
 */
export const PICTOGRAMME_COULEUR = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 1400" width="1400" height="1400" role="img" aria-label="OpenLab Academy">
  <title>OpenLab Academy</title>
  <g transform="translate(80 108)">
    <path d="M 150 24 L 158 46 Q 445 98 573 350 Q 478 62 150 24 Z" fill="#2890C8"/>
    <path d="M 1050 24 L 1042 46 Q 755 98 627 350 Q 722 62 1050 24 Z" fill="#2890C8"/>
    <path d="M 98 141 L 104 163 Q 415 186 561 356 Q 410 146 98 141 Z" fill="#2890C8"/>
    <path d="M 1102 141 L 1096 163 Q 785 186 639 356 Q 790 146 1102 141 Z" fill="#2890C8"/>
    <path d="M 80 208 Q 345 212 578 352 L 578 1182 Q 345 1000 118 968 Z" fill="#244498"/>
    <path d="M 113 241 Q 340 246 551 372 L 551 1146 Q 345 990 148 940 Z" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linejoin="round"/>
    <polyline points="128,322 306,322" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="327" cy="322" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="128,428 250,428 286,391 434,391" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="455" cy="391" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="128,462 205,462 245,493 387,493" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="408" cy="493" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="128,605 250,605 286,568 431,568" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="452" cy="568" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="128,660 210,660 245,627 387,627" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="408" cy="627" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="155,732 281,732" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="302" cy="732" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="268,795 419,795" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="440" cy="795" r="17" fill="#244498" stroke="#FFFFFF" stroke-width="9"/>
    <path d="M 1120 208 Q 855 212 622 352 L 622 1182 Q 855 1000 1082 968 Z" fill="#EC7623"/>
    <path d="M 1087 241 Q 860 246 649 372 L 649 1146 Q 855 990 1052 940 Z" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linejoin="round"/>
    <polyline points="1072,322 894,322" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="873" cy="322" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="1072,428 950,428 914,391 766,391" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="745" cy="391" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="1072,462 995,462 955,493 813,493" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="792" cy="493" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="1072,605 950,605 914,568 769,568" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="748" cy="568" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="1072,660 990,660 955,627 813,627" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="792" cy="627" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="1045,732 919,732" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="898" cy="732" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <polyline points="932,795 781,795" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="760" cy="795" r="17" fill="#EC7623" stroke="#FFFFFF" stroke-width="9"/>
    <path d="M 75 465 C 0 645 205 884 600 916 C 1010 948 1385 650 1122 236 C 1300 590 985 868 600 878 C 248 886 58 702 75 465 Z" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="16" stroke-linejoin="round"/>
    <path d="M 75 465 C 0 645 205 884 600 916 C 1010 948 1385 650 1122 236 C 1300 590 985 868 600 878 C 248 886 58 702 75 465 Z" fill="#FCD80F"/>
  </g>
</svg>`;
