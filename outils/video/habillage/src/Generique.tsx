import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COULEURS, FILET, TEXTE, echelle} from './charte';
import {PICTOGRAMME} from './logo';

/**
 * Le generique d'ouverture : la marque, puis le filet, puis on efface.
 *
 * Il precede le carton de titre, et ne dit pas la meme chose que lui. Le carton annonce *cette seance* ;
 * le generique annonce *l'academie*, et c'est lui qui donne a une suite de videos tournees a des semaines
 * d'intervalle l'air d'appartenir au meme cours.
 *
 * Deux secondes, pas davantage. L'apprenant a clique pour apprendre : au-dela, un generique de cours se
 * saute, et un generique qu'on saute emporte le debut du contenu avec lui. `tests/test_montage.py` fige
 * cette borne.
 *
 * Le pictogramme est le meme que celui du bandeau, pose en gros plutot que redessine : deux dessins de la
 * marque dans la meme video, c'est deja une marque qui flotte.
 */
export const Generique: React.FC<{parcours: string}> = ({parcours}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const e = echelle(height);

  // Le logo monte une fois, avec un amorti serre : une marque ne rebondit pas.
  const pose = spring({frame, fps, config: {damping: 200, mass: 0.6}, durationInFrames: Math.round(fps * 0.8)});
  const echelleLogo = interpolate(pose, [0, 1], [0.88, 1]);

  // Le filet se trace sous le logo, de gauche a droite, une fois celui-ci en place.
  const trace = interpolate(frame, [fps * 0.45, fps * 1.15], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const nom = interpolate(frame, [fps * 0.7, fps * 1.2], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Fondu de sortie : le generique se retire, il ne coupe pas.
  const sortie = interpolate(frame, [fps * 1.6, fps * 2.0], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COULEURS.marine,
        justifyContent: 'center',
        alignItems: 'center',
        opacity: sortie,
      }}
    >
      <div
        style={{
          width: 260 * e,
          height: 260 * e,
          opacity: pose,
          transform: `scale(${echelleLogo})`,
        }}
        dangerouslySetInnerHTML={{__html: PICTOGRAMME.replace('width="1400" height="1400"', 'width="100%" height="100%"')}}
      />

      <div
        style={{
          height: 10 * e,
          width: 520 * e * trace,
          background: FILET,
          backgroundSize: `${520 * e}px 100%`,
          borderRadius: 999,
          marginTop: 44 * e,
        }}
      />

      <div
        style={{
          fontFamily: TEXTE,
          fontSize: 46 * e,
          letterSpacing: 4 * e,
          textTransform: 'uppercase',
          color: COULEURS.ivoire,
          opacity: nom,
          marginTop: 34 * e,
        }}
      >
        OpenLab Academy
      </div>

      <div
        style={{
          fontFamily: TEXTE,
          fontSize: 32 * e,
          color: COULEURS.orangeClair,
          opacity: nom,
          marginTop: 14 * e,
          maxWidth: '70%',
          textAlign: 'center',
        }}
      >
        {parcours}
      </div>
    </AbsoluteFill>
  );
};
