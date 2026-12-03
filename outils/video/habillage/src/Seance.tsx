import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useVideoConfig} from 'remotion';
import {Bandeau} from './Bandeau';
import {Carton} from './Carton';
import {Fond, NatureDuFond} from './Fond';
import {Generique} from './Generique';
import {COULEURS} from './charte';
import {Plaque} from './Plaque';
import {Progression} from './Progression';
import {SousTitres} from './SousTitres';
import {DUREE_VOLET_S, Volet} from './Volet';

/**
 * Le generique precede le carton : il annonce l'academie, le carton annonce la seance.
 *
 * Deux secondes. Toute seconde de plus est prise sur l'attention de quelqu'un qui a clique pour
 * apprendre, et un generique trop long se saute — en emportant le debut du cours.
 */
export const DUREE_GENERIQUE_S = 2;
export const DUREE_CARTON_S = 2.5;
export const DUREE_PLAQUE_S = 2.5;
/** Le bandeau se retire une fois la seance lancee : il rappelle ou l'on est, il n'habite pas l'ecran. */
export const DUREE_BANDEAU_S = 4;

export type Replique = {
  debut: number;
  fin: number;
  texte: string;
};

export type SeanceProps = {
  /**
   * Nom du fichier de la seance, et rien de plus.
   *
   * Le dossier qui le contient est passe au rendu comme dossier public (`--public-dir`), et `staticFile`
   * l'y retrouve. Un chemin de disque ne marcherait pas : Remotion telecharge les ressources d'une
   * composition, et une URL `file:` echoue a la lecture.
   */
  video: string;
  dureeVideo: number;
  titre: string;
  parcours: string;
  seance: number;
  nature: string;
  numeroDemo: number;
  mention: string;
  /**
   * Le plateau : `cadre` encadre une prise opaque, `plein` pose une prise deja detouree.
   *
   * Faute d'ecran derriere l'orateur, le fond est rendu plutot que filme. La valeur vient de
   * `habiller.py`, qui porte la meme liste et refuse tout le reste : une troisieme valeur arrivee par la
   * ligne de commande rendrait un ecran bleu sans vidéo.
   */
  fond: NatureDuFond;
  /** Sous-titres deja analyses, en secondes depuis le debut de la seance (et non du rendu). */
  sousTitres: Replique[];
};

export const Seance: React.FC<SeanceProps> = ({
  video,
  dureeVideo,
  titre,
  parcours,
  mention,
  fond,
  sousTitres,
}) => {
  const {fps} = useVideoConfig();
  const generique = Math.round(DUREE_GENERIQUE_S * fps);
  const carton = Math.round(DUREE_CARTON_S * fps);
  const corps = Math.round(dureeVideo * fps);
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

      <Sequence from={ouverture} durationInFrames={corps}>
        <Fond nature={fond}>
          {video ? (
            <OffthreadVideo src={staticFile(video)} />
          ) : (
            // Dans le Studio, sans propriete : un aplat plutot qu'un ecran noir qu'on prend pour une panne.
            <AbsoluteFill style={{backgroundColor: COULEURS.nuit}} />
          )}
        </Fond>
        <Sequence durationInFrames={Math.round(DUREE_BANDEAU_S * fps)}>
          <Bandeau parcours={parcours} mention={mention} />
        </Sequence>
        <Progression />
        <SousTitres repliques={sousTitres} />
      </Sequence>

      <Sequence from={ouverture + corps}>
        <Plaque parcours={parcours} />
      </Sequence>

      {/*
        Les volets passent en dernier : ils recouvrent tout, y compris les sous-titres, le temps du
        balayage. Chacun est centre sur une jointure — il mord la fin de la sequence qui s'acheve et le
        debut de celle qui commence — et sa duree n'entre jamais dans le total du rendu.
      */}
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
