import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COULEURS, FILET, TITRAGE, echelle} from './charte';
import {Constellation} from './Constellation';
import {PICTOGRAMME_COULEUR} from './logo';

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
        Deux lueurs qui derivent, tres lentement, derriere la prise.

        Un aplat strictement fixe pendant trois minutes se lit comme une image figee : l'apprenant remue
        la souris pour verifier que la video n'est pas bloquee. Des periodes de vingt secondes et une
        amplitude de quelques pour cent suffisent a dire qu'elle tourne, sans jamais attirer l'oeil — ce
        qui serait pire, l'oeil etant attendu sur l'orateur. Les periodes sont premieres entre elles pour
        que le motif ne se repete pas a l'identique sur la duree d'une seance.
      */}
      <AbsoluteFill
        style={{
          background:
            `radial-gradient(60% 50% at ${32 + 5 * Math.sin((frame / fps) * ((2 * Math.PI) / 21))}% ` +
            `${28 + 4 * Math.cos((frame / fps) * ((2 * Math.PI) / 27))}%, ${COULEURS.marineDouce}55 0%, transparent 70%), ` +
            `radial-gradient(55% 45% at ${72 + 4 * Math.cos((frame / fps) * ((2 * Math.PI) / 23))}% ` +
            `${74 + 5 * Math.sin((frame / fps) * ((2 * Math.PI) / 19))}%, ${COULEURS.ciel}33 0%, transparent 70%)`,
        }}
      />
      {/*
        L'entete du plateau, en haut a **droite** : le bandeau de seance occupe le haut a gauche pendant
        les quatre premieres secondes, et deux blocs au meme endroit se recouvrent — ce qui ne se voit
        qu'au rendu, jamais dans une chaine verte.

        La regle de style est la pour une seule raison : le SVG de la charte porte ses propres
        `width="1400" height="1400"`, qu'il garde en etant recopie tel quel. Sans elle, il se dessine a sa
        taille et deborde l'entete — constate au premier rendu.
      */}
      <style>{'.ol-picto > svg { width: 100%; height: 100%; display: block; }'}</style>

      {/*
        Le coin haut droit ne porte plus le logo : il est descendu dans l'image, et une marque montree
        deux fois est une marque qui flotte. Ce qui le remplace reprend le motif de circuit du
        pictogramme — voir `Constellation.tsx`.
      */}
      <Constellation />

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

            {/*
              La marque, en couleurs et en grand, dans le mur laisse libre a gauche de l'orateur.

              Cette zone est a 254-255 du debut a la fin des deux prises — mesure image par image : le
              mur y est brule, il n'y a rien a y perdre et toute la place a y gagner. Le pictogramme
              **couleur** est le seul qui tienne sur ce blanc : le blanc y serait invisible, le marine y
              ferait une tache morte.

              Il est pose **dans** le cadre, donc rogne avec lui. Le jour ou l'orateur se recentrera, ou
              ou la prise passera en `plein`, cette zone cessera d'etre libre : c'est alors le logo qu'il
              faudra remonter sur le plateau, pas l'orateur qu'il faudra deplacer.
            */}
            <div
              className="ol-marque"
              style={{
                position: 'absolute',
                left: '7%',
                top: '18%',
                width: '27%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                opacity: interpolate(frame, [fps * 0.4, fps * 1.2], [0, 0.95], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                }),
              }}
            >
              <div
                className="ol-picto"
                style={{width: '100%'}}
                dangerouslySetInnerHTML={{__html: PICTOGRAMME_COULEUR}}
              />
              {/*
                Le nom, sous le pictogramme et dans le meme flux : une colonne, et non deux blocs
                absolus. Poses tous deux en `top: 18%`, il aurait fallu decaler le second de la
                hauteur du premier — et `translateY(100%)` decale un element de *sa* hauteur, pas
                de celle du voisin. Le nom serait tombe sur le logo.

                En marine, et non en blanc : le mur est brule a 254-255, un texte blanc y
                disparaitrait. L'objection faite plus haut au marine visait le *pictogramme* — une
                forme pleine y aurait fait une tache morte ; quelques lettres, elles, se lisent.
              */}
              <div
                className="ol-nom"
                style={{
                  marginTop: 14 * e,
                  fontFamily: TITRAGE,
                  fontSize: 46 * e,
                  fontWeight: 800,
                  letterSpacing: 2 * e,
                  color: COULEURS.marine,
                  textAlign: 'center',
                  whiteSpace: 'nowrap',
                }}
              >
                OpenLab Academy
              </div>
            </div>
          </div>
        </AbsoluteFill>
      ) : (
        children
      )}

      {/*
        Le filet, en pied : la meme signature que les cartons, et il ne mord pas sur les sous-titres.

        Il est **estompe**, parce qu'il sert aussi de rail a la barre de progression, qui le repasse en
        pleines couleurs jusqu'a l'endroit ou l'on en est. A pleine opacite les deux se confondaient et
        la progression ne se voyait pas — constate au rendu, et sur rien d'autre.
      */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 8 * e,
          backgroundImage: FILET,
          opacity: 0.22,
        }}
      />
    </AbsoluteFill>
  );
};
