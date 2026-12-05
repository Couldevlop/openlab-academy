import {CalculateMetadataFunction, Composition} from 'remotion';
import {DUREE_CARTON_S, DUREE_GENERIQUE_S, DUREE_PLAQUE_S, Seance, SeanceProps} from './Seance';
import {VoixOff, VoixOffProps} from './VoixOff';

export const FPS = 30;
export const LARGEUR = 1920;
export const HAUTEUR = 1080;

/**
 * La duree du rendu vient de la seance, que le script Python a deja mesuree.
 *
 * On ne sonde pas la video ici : il faudrait soit un navigateur qui ouvre un fichier local, soit `ffprobe`
 * relance par Node. Les deux marchent un jour sur deux. `habiller.py` lit l'en-tete avec le meme ffmpeg qui
 * a produit le fichier, et passe la valeur. Si elle manque, on refuse plutot que de rendre une video
 * tronquee a la duree par defaut — personne ne regarde un rendu jusqu'au bout avant de le publier.
 */
const calculateMetadata: CalculateMetadataFunction<SeanceProps> = ({props}) => {
  if (!props.dureeVideo || props.dureeVideo <= 0) {
    throw new Error(
      'dureeVideo manquante ou nulle : lancez habiller.py, qui la mesure, plutot que remotion render a la main',
    );
  }
  // Toute sequence posee dans `Seance.tsx` doit figurer ici : une sequence oubliee ne fait pas echouer
  // le rendu, elle tronque la fin. `tests/test_montage.py` le verifie constante par constante.
  const total = DUREE_GENERIQUE_S + DUREE_CARTON_S + props.dureeVideo + DUREE_PLAQUE_S;
  return {durationInFrames: Math.ceil(total * FPS), fps: FPS};
};

/**
 * Un explicatif de voix off : meme habillage, mais une bande son au lieu d'une prise.
 *
 * Le total suit la meme regle que celui de la seance, et pour la meme raison : une sequence qui
 * allonge la composition sans allonger le rendu ne casse rien — elle tronque la plaque de fin, la
 * derniere seconde du fichier, celle que personne ne regarde avant de publier.
 */
const calculateMetadataVoixOff: CalculateMetadataFunction<VoixOffProps> = ({props}) => {
  if (!props.dureeAudio || props.dureeAudio <= 0) {
    throw new Error(
      'dureeAudio manquante ou nulle : lancez monter_voix_off.py, qui la mesure avec ffprobe, plutot que remotion render a la main',
    );
  }
  const totalVoixOff = DUREE_GENERIQUE_S + DUREE_CARTON_S + props.dureeAudio + DUREE_PLAQUE_S;
  return {durationInFrames: Math.ceil(totalVoixOff * FPS), fps: FPS};
};

export const Racine: React.FC = () => (
  <>
  <Composition
    id="seance"
    component={Seance}
    durationInFrames={FPS * 10}
    fps={FPS}
    width={LARGEUR}
    height={HAUTEUR}
    calculateMetadata={calculateMetadata}
    defaultProps={
      {
        video: '',
        dureeVideo: 10,
        titre: 'Titre de la seance',
        parcours: 'Nom du parcours',
        seance: 1,
        nature: 'intro',
        numeroDemo: 0,
        mention: 'Seance 01 · Introduction',
        fond: 'cadre',
        sousTitres: [],
      } satisfies SeanceProps
    }
    />
    <Composition
      id="voix-off"
      component={VoixOff}
      durationInFrames={FPS * 10}
      fps={FPS}
      width={LARGEUR}
      height={HAUTEUR}
      calculateMetadata={calculateMetadataVoixOff}
      defaultProps={
        {
          titre: 'Titre de la seance',
          parcours: 'Nom du parcours',
          mention: 'Seance 02 · Introduction',
          audio: '',
          dureeAudio: 10,
          vues: [],
        } satisfies VoixOffProps
      }
    />
  </>
);
