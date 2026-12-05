import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COULEURS, FILET, echelle} from './charte';

/**
 * Le volet de transition : un pan marine borde du filet de l'academie, qui balaie l'ecran.
 *
 * Pourquoi un volet, et pas un fondu : entre le generique et le carton, puis entre le carton et la prise,
 * deux aplats marine se succedent. Un fondu entre deux fonds de meme couleur ne se voit pas — seul le
 * texte change, et le changement a l'air d'un defaut d'affichage. Le volet, lui, donne une direction au
 * montage : on avance.
 *
 * Il **chevauche** les sequences qu'il relie et ne s'ajoute jamais a la duree du rendu. Pose bout a bout,
 * il allongerait la video d'un pan marine a chaque jointure. `tests/test_montage.py` fige cette regle,
 * parce qu'elle ne se verrait qu'a la toute fin du fichier, la ou personne ne relit.
 *
 * Ecrit a la main plutot qu'avec `@remotion/transitions` : une dependance de plus pour deux
 * interpolations, sur un poste ou `npm install` est deja la partie fragile de la chaine.
 */
export const DUREE_VOLET_S = 0.5;

export const Volet: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const e = echelle(height);
  const duree = DUREE_VOLET_S * fps;

  // Le pan entre par la droite, couvre, puis sort par la gauche : un seul geste, jamais un aller-retour.
  const avance = interpolate(frame, [0, duree], [0, 2], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // Accelere au milieu : un balayage a vitesse constante a l'air mecanique.
  const adouci = avance < 1 ? 1 - Math.pow(1 - avance, 3) : 1 + Math.pow(avance - 1, 3);
  const x = interpolate(adouci, [0, 1, 2], [100, 0, -100]);

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{backgroundColor: COULEURS.marine, transform: `translateX(${x}%)`}}>
        {/* Le filet borde le pan : c'est lui qu'on voit passer, et c'est la marque. */}
        <AbsoluteFill style={{background: FILET, width: 14 * e, left: 'auto', right: -14 * e}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
