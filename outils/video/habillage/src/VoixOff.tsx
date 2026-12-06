import {AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {Bandeau} from './Bandeau';
import {Carton} from './Carton';
import {Generique} from './Generique';
import {COULEURS, TITRAGE, echelle} from './charte';
import {Plaque} from './Plaque';
import {Progression} from './Progression';
import {DUREE_VOLET_S, Volet} from './Volet';

/**
 * Les trois durees d'habillage sont celles de `Seance.tsx`, et elles y sont lues, non recopiees.
 *
 * Deux copies d'une meme duree finissent par diverger, et celle-ci decide si un script tient sous
 * les deux minutes du catalogue. `voix_off.habillage_s()` les lit dans Seance.tsx cote Python ; les
 * reexporter ici fait que les deux compositions ne peuvent pas s'habiller differemment sans qu'on
 * le voie.
 */
export {DUREE_BANDEAU_S, DUREE_CARTON_S, DUREE_GENERIQUE_S, DUREE_PLAQUE_S} from './Seance';
import {DUREE_BANDEAU_S, DUREE_CARTON_S, DUREE_GENERIQUE_S} from './Seance';

/** Le fondu d'un dessin a l'autre. Court : il relie deux idees, il ne les separe pas. */
const FONDU_S = 0.4;

/** Le fondu d'une etape a la suivante, a l'interieur d'un meme dessin. Plus court encore : ce
 * n'est pas un changement d'idee, c'est un trait de plus sur la meme feuille. */
const ETAPE_S = 0.35;

/**
 * La part du bloc pendant laquelle le dessin se construit. Le reste le laisse entier a l'ecran.
 *
 * Sans ce reste, la derniere etape apparaitrait juste avant la coupe et personne ne la lirait :
 * le dessin complet est justement celui que la voix vient de finir d'expliquer.
 */
const CONSTRUCTION = 0.72;

export type Vue = {
  /** Secondes depuis le debut de la bande son, et non depuis le debut du rendu. */
  debut: number;
  fin: number;
  /** Nom du fichier dans le dossier public du rendu. Jamais un chemin de disque : une URL `file:`
   * echoue a la lecture, Remotion telechargeant les ressources d'une composition. */
  fichier: string;
  /**
   * Les etapes du dessin, dans l'ordre, et cumulatives : l'etape 3 porte les couches 1 a 3.
   *
   * C'est ce qui rend l'explicatif anime plutot que fixe. Les notes du script decrivent toutes un
   * mouvement — « en deux temps », « s'empilent, nommees a mesure », « se remplit ligne a ligne » —
   * et une image posee d'un coup perd exactement ce que la voix est en train de dire.
   *
   * Une figure pas encore decoupee porte ici son seul fichier entier : elle reste fixe, elle ne
   * disparait pas du film.
   */
  etapes: string[];
  titre: string;
};

export type VoixOffProps = {
  titre: string;
  parcours: string;
  mention: string;
  /** Nom du fichier de la bande, dans le meme dossier public que les dessins. */
  audio: string;
  /** Mesuree par ffprobe cote Python : sans elle, le film s'arreterait avant la derniere phrase. */
  dureeAudio: number;
  vues: Vue[];
};

/**
 * Un dessin, pose le temps de son bloc, avec son titre.
 *
 * Le mouvement vient de `useCurrentFrame` et de rien d'autre : une `transition` ou une `animation`
 * CSS s'anime dans le Studio et sort figee du rendu, ce qui ne se voit qu'en regardant le fichier.
 */
const Vue: React.FC<{vue: Vue; hauteur: number}> = ({vue, hauteur}) => {
  const {fps} = useVideoConfig();
  const frame = useCurrentFrame();
  const duree = Math.max(1, Math.round((vue.fin - vue.debut) * fps));
  const fondu = Math.round(FONDU_S * fps);
  const k = echelle(hauteur);

  const etapes = vue.etapes.length > 0 ? vue.etapes : [vue.fichier];
  // La premiere etape est la a l'ouverture du bloc ; les suivantes se posent a intervalle egal sur
  // la part construite. `Math.max(1, …)` garde un intervalle non nul quand le bloc est tres court,
  // auquel cas les etapes se succedent image par image plutot que de se superposer toutes.
  const pas = Math.max(1, Math.round((duree * CONSTRUCTION) / etapes.length));
  const fonduEtape = Math.max(1, Math.round(ETAPE_S * fps));

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COULEURS.nuit,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 40 * k,
        padding: 90 * k,
        opacity: interpolate(frame, [0, fondu, duree - fondu, duree], [0, 1, 1, 0], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      {/*
        Les etapes sont empilees et non echangees : chacune contient les precedentes, et la nouvelle
        se pose par-dessus en fondu. Rien ne disparait jamais de l'ecran, ce qui est le propre d'un
        dessin qu'on complete — un echange ferait clignoter le dessin entier a chaque trait.

        La hauteur est portee par le conteneur et non par chaque image : des images en position
        absolue n'ont pas de hauteur propre, et la pile s'effondrerait sous le titre.
      */}
      <div style={{position: 'relative', width: '100%', height: '72%'}}>
        {etapes.map((etape, rang) => (
          <Img
            key={etape}
            src={staticFile(etape)}
            style={{
              position: 'absolute',
              inset: 0,
              width: '100%',
              height: '100%',
              objectFit: 'contain',
              opacity:
                rang === 0
                  ? 1
                  : interpolate(frame, [rang * pas, rang * pas + fonduEtape], [0, 1], {
                      extrapolateLeft: 'clamp',
                      extrapolateRight: 'clamp',
                      easing: Easing.bezier(0.16, 1, 0.3, 1),
                    }),
            }}
          />
        ))}
      </div>
      <div
        style={{
          color: COULEURS.ivoire,
          fontFamily: TITRAGE,
          fontSize: 44 * k,
          fontWeight: 600,
          textAlign: 'center',
          letterSpacing: 0.5 * k,
        }}
      >
        {vue.titre}
      </div>
    </AbsoluteFill>
  );
};

export const VoixOff: React.FC<VoixOffProps> = ({titre, parcours, mention, audio, dureeAudio, vues}) => {
  const {fps, height} = useVideoConfig();
  const generique = Math.round(DUREE_GENERIQUE_S * fps);
  const carton = Math.round(DUREE_CARTON_S * fps);
  const corps = Math.round(dureeAudio * fps);
  const ouverture = generique + carton;
  const volet = Math.round(DUREE_VOLET_S * fps);
  const demiVolet = Math.round(volet / 2);

  return (
    <AbsoluteFill style={{backgroundColor: COULEURS.nuit}}>
      <Sequence durationInFrames={generique}>
        <Generique parcours={parcours} />
      </Sequence>

      <Sequence from={generique} durationInFrames={carton}>
        <Carton titre={titre} parcours={parcours} mention={mention} />
      </Sequence>

      {/*
        La bande et les dessins partent de `ouverture`, et non de zero : le generique et le carton
        passent avant. Les instants des vues sont comptes depuis la bande, et c'est cette sequence
        qui les decale — les decaler aussi cote Python les compterait deux fois.
      */}
      <Sequence from={ouverture} durationInFrames={corps}>
        <Audio src={staticFile(audio)} />
        {vues.map((vue) => (
          <Sequence
            key={`${vue.debut}-${vue.fichier}`}
            from={Math.round(vue.debut * fps)}
            durationInFrames={Math.max(1, Math.round((vue.fin - vue.debut) * fps))}
          >
            <Vue vue={vue} hauteur={height} />
          </Sequence>
        ))}
        <Sequence durationInFrames={Math.round(DUREE_BANDEAU_S * fps)}>
          <Bandeau parcours={parcours} mention={mention} />
        </Sequence>
        <Progression />
      </Sequence>

      <Sequence from={ouverture + corps}>
        <Plaque parcours={parcours} />
      </Sequence>

      {/* Les volets chevauchent les jointures et n'entrent jamais dans le total du rendu. */}
      <Sequence from={generique - demiVolet} durationInFrames={volet}>
        <Volet />
      </Sequence>
      <Sequence from={ouverture - demiVolet} durationInFrames={volet}>
        <Volet />
      </Sequence>
      <Sequence from={ouverture + corps - demiVolet} durationInFrames={volet}>
        <Volet />
      </Sequence>
    </AbsoluteFill>
  );
};
