import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COULEURS, echelle} from './charte';

/**
 * La constellation : des noeuds relies, qui respirent, dans le coin que le logo a quitte.
 *
 * Ce n'est pas un ornement pris au hasard. Le pictogramme de la charte est un livre parcouru de **pistes
 * de circuit terminees par des pastilles** : la constellation reprend ce motif, agrandi et mis en
 * mouvement. Le coin haut droit continue donc de parler de la marque sans en reafficher le logo — qui
 * est descendu dans l'image, et qu'on ne montre pas deux fois.
 *
 * Elle dit aussi quelque chose du cours : un agent est un graphe d'appels, pas une boite. L'image est
 * juste, et c'est la seule raison de la preferer a une forme decorative.
 *
 * **Rien n'est tire au hasard.** Les positions sont ecrites, et chaque noeud ne respire que par une
 * sinusoide de sa propre periode. Un tirage par image stroboscoperait — un defaut invisible sur une
 * image fixe, donc invisible en relecture, et penible des la premiere seconde de lecture.
 *
 * Elle reste **pale** : l'oeil est attendu sur l'orateur. Si on la remarque, elle est ratee.
 */

/** x, y en parts de la boite ; periode de respiration en secondes ; couleur de la charte. */
const NOEUDS = [
  {x: 0.12, y: 0.22, periode: 7, couleur: COULEURS.ciel},
  {x: 0.44, y: 0.08, periode: 9, couleur: COULEURS.orange},
  {x: 0.78, y: 0.26, periode: 6, couleur: COULEURS.soleil},
  {x: 0.28, y: 0.56, periode: 11, couleur: COULEURS.marineDouce},
  {x: 0.62, y: 0.62, periode: 8, couleur: COULEURS.ciel},
  {x: 0.92, y: 0.74, periode: 10, couleur: COULEURS.orange},
  {x: 0.06, y: 0.86, periode: 13, couleur: COULEURS.marineDouce},
] as const;

/** Les liaisons, par indices de noeuds : un graphe lisible, pas un maillage complet. */
const LIAISONS = [
  [0, 1],
  [1, 2],
  [0, 3],
  [3, 4],
  [1, 4],
  [4, 5],
  [2, 5],
  [3, 6],
] as const;

export const Constellation: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const e = echelle(height);
  const seconde = frame / fps;

  const largeur = 320 * e;
  const hauteur = 200 * e;

  // Une seule parution, au lancement de la seance : elle s'installe et ne bouge plus d'ensemble.
  const parue = interpolate(frame, [0, fps * 1.2], [0, 1], {extrapolateRight: 'clamp'});

  const respire = (periode: number, decalage: number) =>
    0.5 + 0.5 * Math.sin((seconde / periode) * 2 * Math.PI + decalage);

  return (
    <AbsoluteFill
      style={{
        position: 'absolute',
        top: 44 * e,
        right: 56 * e,
        left: 'auto',
        bottom: 'auto',
        width: largeur,
        height: hauteur,
        opacity: parue * 0.72,
      }}
    >
      <svg width={largeur} height={hauteur} viewBox={`0 0 ${largeur} ${hauteur}`}>
        {LIAISONS.map(([a, b], i) => {
          const na = NOEUDS[a];
          const nb = NOEUDS[b];
          // Chaque liaison s'eclaire a son rythme : le graphe a l'air parcouru, pas allume.
          const vif = respire(5 + i, i * 1.7);
          return (
            <line
              key={`l${i}`}
              x1={na.x * largeur}
              y1={na.y * hauteur}
              x2={nb.x * largeur}
              y2={nb.y * hauteur}
              stroke={COULEURS.ivoire}
              strokeWidth={1.6 * e}
              strokeLinecap="round"
              opacity={0.14 + 0.26 * vif}
            />
          );
        })}

        {NOEUDS.map((n, i) => {
          const vif = respire(n.periode, i * 0.9);
          return (
            <g key={`n${i}`}>
              {/* Le halo donne la respiration ; le point, lui, reste net. */}
              <circle
                cx={n.x * largeur}
                cy={n.y * hauteur}
                r={(7 + 5 * vif) * e}
                fill={n.couleur}
                opacity={0.1 + 0.18 * vif}
              />
              <circle cx={n.x * largeur} cy={n.y * hauteur} r={4.2 * e} fill={n.couleur} opacity={0.95} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
