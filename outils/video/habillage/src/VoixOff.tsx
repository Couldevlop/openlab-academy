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

/**
 * Le fondu d'une etape a la suivante, a l'interieur d'un meme dessin.
 *
 * Plus court que celui d'un dessin a l'autre : ce n'est pas un changement d'idee, c'est un trait
 * de plus sur la meme feuille. Il demarre a l'instant ou la phrase est dite, et non avant : un
 * trait qui apparait pendant qu'on l'annonce devance la voix au lieu de l'accompagner.
 */
const ETAPE_S = 0.35;

export type Etape = {
  /** Nom du fichier de cette etape dans le dossier public du rendu. */
  fichier: string;
  /**
   * Secondes depuis le debut de la bande son, comme `Vue.debut` : l'instant ou la ligne du script
   * que ce trait dessine est prononcee sur la prise.
   *
   * Cale cote Python sur la transcription, et non reparti a intervalle egal. Mesure sur la seance
   * 03, l'ecart d'une repartition uniforme montait a neuf secondes : le dessin illustrait alors la
   * phrase precedente, ce qui est pire que pas de dessin.
   */
  debut: number;
};

export type Vue = {
  /** Secondes depuis le debut de la bande son, et non depuis le debut du rendu. */
  debut: number;
  fin: number;
  /** Nom du fichier dans le dossier public du rendu. Jamais un chemin de disque : une URL `file:`
   * echoue a la lecture, Remotion telechargeant les ressources d'une composition. */
  fichier: string;
  /**
   * Les traits du dessin, dans l'ordre, et cumulatifs : l'etape 3 porte les couches 1 a 3.
   *
   * C'est ce qui rend l'explicatif anime plutot que fixe. Une couche de dessin est une ligne du
   * script, et elle se pose a l'instant ou cette ligne est dite. Une image posee d'un coup perd
   * exactement ce que la voix est en train de dire.
   *
   * Une figure pas encore decoupee porte ici son seul fichier entier, date de l'ouverture du bloc :
   * elle reste fixe, elle ne disparait pas du film.
   */
  etapes: Etape[];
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

  const etapes = vue.etapes.length > 0 ? vue.etapes : [{fichier: vue.fichier, debut: vue.debut}];
  const fonduEtape = Math.max(1, Math.round(ETAPE_S * fps));
  // Les instants sont comptes depuis la bande, comme `vue.debut` ; la sequence du bloc part de
  // `vue.debut`, d'ou la soustraction. L'oublier poserait chaque trait avec le decalage du bloc
  // entier, soit jusqu'a une minute et demie de retard sur le dernier.
  //
  // Calcules ici et non dans le rendu : un `return` de plus dans le corps du composant rendrait
  // ambigu le decoupage du fichier sur lequel s'appuient les gardes de structure.
  const traits = etapes.map((etape) => ({
    fichier: etape.fichier,
    quand: Math.round((etape.debut - vue.debut) * fps),
  }));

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
        {traits.map((trait, rang) => (
          <Img
            key={trait.fichier}
            src={staticFile(trait.fichier)}
            style={{
              position: 'absolute',
              inset: 0,
              width: '100%',
              height: '100%',
              objectFit: 'contain',
              opacity:
                rang === 0
                  ? 1
                  : interpolate(frame, [trait.quand, trait.quand + fonduEtape], [0, 1], {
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
