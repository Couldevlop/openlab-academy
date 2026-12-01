import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COULEURS, FILET, TITRAGE, echelle} from './charte';
import {PICTOGRAMME} from './logo';

/** Les deux entrees admises. `habiller.py` porte la meme liste, et un test confronte les deux. */
export type NatureDuFond = 'cadre' | 'plein';

/**
 * Le plateau qu'on n'a pas.
 *
 * Faute d'un ecran derriere l'orateur, il est rendu : bleu nuit de la charte, pictogramme et nom en haut
 * a gauche, filet de l'academie en pied. La prise se pose dessus.
 *
 * **Deux entrees, une seule composition.** `cadre` encadre une prise opaque — c'est le cas d'aujourd'hui,
 * et c'est aussi la seule voie sure sans fond vert *ni lampe pour l'eclairer* : un vert mal eclaire donne
 * un detourage en dentelle, pire que pas de detourage du tout. `plein` pose a plein cadre une image deja
 * detouree, a fond transparent. Le jour ou la lumiere suivra, seul un filtre `ffmpeg` en amont change :
 * ni ce composant, ni le reste de l'habillage. La prise d'aujourd'hui n'est donc pas du travail jete.
 *
 * Le pictogramme est pose par `dangerouslySetInnerHTML` : le SVG de la charte est ainsi recopie **tel
 * quel**, sans traduire un seul attribut en JSX — une conversion a la main sur vingt elements est
 * exactement le genre d'erreur qui ne se voit qu'au rendu. La chaine vient de `logo.ts`, que le depot
 * confronte au fichier de la charte.
 */
export const Fond: React.FC<{nature: NatureDuFond; children: React.ReactNode}> = ({
  nature,
  children,
}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const e = echelle(height);

  return (
    <AbsoluteFill style={{backgroundColor: COULEURS.marine}}>
      {/*
        L'entete du plateau, en haut a **droite** : le bandeau de seance occupe le haut a gauche pendant
        les quatre premieres secondes, et deux blocs au meme endroit se recouvrent — ce qui ne se voit
        qu'au rendu, jamais dans une chaine verte.

        La regle de style est la pour une seule raison : le SVG de la charte porte ses propres
        `width="1400" height="1400"`, qu'il garde en etant recopie tel quel. Sans elle, il se dessine a sa
        taille et deborde l'entete — constate au premier rendu.
      */}
      <style>{'.ol-picto > svg { width: 100%; height: 100%; display: block; }'}</style>
      <div
        style={{
          position: 'absolute',
          top: 48 * e,
          right: 64 * e,
          display: 'flex',
          alignItems: 'center',
          gap: 18 * e,
          opacity: interpolate(frame, [0, fps * 0.6], [0, 0.92], {extrapolateRight: 'clamp'}),
        }}
      >
        <div
          className="ol-picto"
          style={{width: 56 * e, height: 56 * e}}
          dangerouslySetInnerHTML={{__html: PICTOGRAMME}}
        />
        <span
          style={{
            fontFamily: TITRAGE,
            fontSize: 28 * e,
            fontWeight: 700,
            letterSpacing: 1.5 * e,
            color: COULEURS.ivoire,
          }}
        >
          OpenLab Academy
        </span>
      </div>

      {/*
        La prise. Encadree, elle garde ses proportions : une boite libre l'etirerait sans le dire.

        62 % de large, soit 1190 x 669 pour un cadre de 1920 x 1080, centre : il reste 205 px au-dessus et
        autant au-dessous. Le bandeau et les sous-titres mordent volontairement sur ces bords — c'est la
        convention de l'incrustation, et l'orateur, cadre au centre, n'est jamais couvert. Elargir l'encadre
        change cela : a 74 % il passait sous le bandeau en plein milieu, et le visage avec.
      */}
      {nature === 'cadre' ? (
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
          <div
            style={{
              width: '62%',
              aspectRatio: '16 / 9',
              borderRadius: 26 * e,
              overflow: 'hidden',
              backgroundColor: COULEURS.nuit,
              boxShadow: `0 ${26 * e}px ${64 * e}px rgba(0, 10, 28, 0.55)`,
              scale: interpolate(frame, [0, fps * 0.5], [0.985, 1], {
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
                output: 'perceptual-scale',
              }),
            }}
          >
            {children}
          </div>
        </AbsoluteFill>
      ) : (
        children
      )}

      {/* Le filet, en pied : la meme signature que les cartons, et il ne mord pas sur les sous-titres. */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 8 * e,
          backgroundImage: FILET,
        }}
      />
    </AbsoluteFill>
  );
};
