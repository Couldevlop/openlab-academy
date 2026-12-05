import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {FILET, echelle} from './charte';

/**
 * Le filet de l'academie, tire au bas de l'ecran au rythme de la seance.
 *
 * Il dit une chose utile et une seule : ou on en est. Un apprenant qui regarde une capsule dans un LMS
 * n'a pas toujours la barre du lecteur sous les yeux — elle se masque, et sur telephone elle disparait au
 * bout de trois secondes. Le filet, lui, est dans l'image.
 *
 * Il est **fin** et colle au bord : les sous-titres occupent le bas de l'ecran du debut a la fin de la
 * seance, et tout ce qui s'y pose leur mange une ligne. Le bandeau l'a deja fait une fois.
 */
export const Progression: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames, height} = useVideoConfig();
  const e = echelle(height);
  const hauteur = 8;
  const part = Math.min(1, frame / Math.max(1, durationInFrames - 1));

  return (
    <AbsoluteFill style={{justifyContent: 'flex-end'}}>
      <div
        style={{
          height: hauteur * e,
          width: `${part * 100}%`,
          background: FILET,
          backgroundSize: `${100 / Math.max(part, 0.001)}% 100%`,
        }}
      />
    </AbsoluteFill>
  );
};
