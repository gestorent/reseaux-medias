import { readFileSync, realpathSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

/**
 * Copie autonome de `scripts/videos-voix.mts` (dépôt gestorent-app) pour le dossier
 * des réseaux : même voix, même phonème, aucune dépendance au dépôt de l'app.
 *
 * La voix off des vidéos d'aide (chantier `videos-voix`) : Azure Neural TTS,
 * en SSML. Décisions de Gabriel (12.11.2026) rendues permanentes ici :
 *
 * - voix par défaut `fr-FR-VivienneMultilingualNeural`, ton naturel (aucun
 *   `mstts:express-as`), débit −3 % ;
 * - « Gestorent » se prononce toujours par le phonème de l'essai 5,
 *   `ʒɛs.tɔ.ˈʁɛnt`, posé automatiquement sur chaque occurrence du mot.
 *
 * ⛔ **La clé ne sert qu'à l'en-tête HTTP** : jamais affichée, jamais dans le
 * SSML, jamais dans un message d'erreur (le corps d'une réponse en échec n'est
 * pas lu, l'erreur réseau d'origine n'est pas chaînée en `cause`).
 *
 * Lancement, depuis le dossier des réseaux (clés dans son `.env`, hors git) :
 * `node --env-file=.env outils/voix/voix.mjs <texte.txt> <sortie.mp3> [--langue de]`
 */

export const VOIX_PAR_DEFAUT = "fr-FR-VivienneMultilingualNeural";
export const DEBIT_PAR_DEFAUT = "-3%";
export const LANGUE_PAR_DEFAUT = "fr-FR";

/** Essai 5, choisi par Gabriel. */
export const IPA_GESTORENT = "ʒɛs.tɔ.ˈʁɛnt";
export const PHONEME_GESTORENT = phoneme("Gestorent");

/** Les quatre langues du produit ; une étiquette complète (`de-CH`) passe aussi. */
const LANGUES = {
  fr: "fr-FR",
  de: "de-DE",
  en: "en-US",
  it: "it-IT",
};

const FORMAT_SORTIE = "audio-24khz-96kbitrate-mono-mp3";


function phoneme(mot) {
  return `<phoneme alphabet="ipa" ph="${IPA_GESTORENT}">${mot}</phoneme>`;
}

/**
 * Les balises SSML admises dans un texte de voix off ; toute autre (`<audio>`,
 * `<voice>`…) est échappée et se lit comme du texte.
 */
const BALISE =
  /<\/?(phoneme|sub|break|emphasis|lang|say-as|prosody)\b(?:\s+[\w:-]+="[^"<>&]*")*\s*\/?>/g;

/** Contenu déjà prononcé autrement : la marque n'y est pas rebalisée. */
const PRONONCE = new Set(["phoneme", "sub"]);


function segmenter(fragment) {
  const segments = [];
  let curseur = 0;

  for (const trouve of fragment.matchAll(BALISE)) {
    if (trouve.index > curseur) {
      segments.push({ texte: fragment.slice(curseur, trouve.index) });
    }
    segments.push({ balise: trouve[0], nom: trouve[1] });
    curseur = trouve.index + trouve[0].length;
  }
  if (curseur < fragment.length) {
    segments.push({ texte: fragment.slice(curseur) });
  }

  return segments;
}

function echapper(texte) {
  return texte.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

/**
 * Le mot seul, majuscule initiale ou non, au singulier. Exclus : un mot collé
 * (`Gestorents`, `Gestorent-App`), une adresse (`gestorent.ch`,
 * `app.gestorent.ch`, `/gestorent`, `contact@gestorent.ch`). Le point final
 * d'une phrase (« … Gestorent. ») reste une occurrence.
 */
const MARQUE = /(?<![\p{L}\p{N}_./@:-])([Gg]estorent)(?![\p{L}\p{N}_/@-]|\.[\p{L}\p{N}])/gu;

/**
 * Pose le phonème sur chaque « Gestorent » d'un fragment SSML dont le texte
 * est déjà échappé. Idempotente : ni le contenu d'un `<phoneme>` ou d'un
 * `<sub>`, ni un attribut ne sont touchés.
 */
export function baliserMarque(fragment) {
  let profondeur = 0;

  return segmenter(fragment)
    .map((segment) => {
      if ("balise" in segment) {
        if (PRONONCE.has(segment.nom) && !segment.balise.endsWith("/>")) {
          profondeur = segment.balise.startsWith("</") ? Math.max(0, profondeur - 1) : profondeur + 1;
        }
        return segment.balise;
      }
      return profondeur > 0 ? segment.texte : segment.texte.replace(MARQUE, (mot) => phoneme(mot));
    })
    .join("");
}

/**
 * Graphie phonétique des mots mal lus (`prononciation.json`, partagé avec `tts.py`) :
 * le texte garde l'orthographe affichée, seule la voix reçoit l'alias.
 */
const DICTIONNAIRE = JSON.parse(readFileSync(new URL("./prononciation.json", import.meta.url), "utf8"));

function baliserPrononciation(fragment, langue) {
  const mots = Object.entries(DICTIONNAIRE[langue.slice(0, 2)] ?? {});
  let profondeur = 0;

  return segmenter(fragment)
    .map((segment) => {
      if ("balise" in segment) {
        if (PRONONCE.has(segment.nom) && !segment.balise.endsWith("/>")) {
          profondeur = segment.balise.startsWith("</") ? Math.max(0, profondeur - 1) : profondeur + 1;
        }
        return segment.balise;
      }
      if (profondeur > 0) return segment.texte;
      return mots.reduce(
        (texte, [mot, alias]) =>
          texte.replace(new RegExp(`(?<![\\p{L}\\p{N}_-])${mot}(?![\\p{L}\\p{N}_-])`, "gu"), `<sub alias="${alias}">${mot}</sub>`),
        segment.texte,
      );
    })
    .join("");
}

function langueValide(langue) {
  const etiquette = LANGUES[langue] ?? langue;

  if (!/^[a-z]{2}-[A-Z]{2}$/.test(etiquette)) {
    throw new Error("Langue refusée : fr, de, en, it ou une étiquette xx-YY.");
  }
  return etiquette;
}

/**
 * Le SSML complet d'un texte de voix off. Le texte est du texte : `&`, `<`, `>`
 * sont échappés, sauf les balises SSML admises (`BALISE`), qui passent telles
 * quelles. Aucun réseau.
 */
export function construireSsml(texte, options = {}) {
  const langue = langueValide(options.langue ?? LANGUE_PAR_DEFAUT);
  const voix = options.voix ?? VOIX_PAR_DEFAUT;
  const debit = options.debit ?? DEBIT_PAR_DEFAUT;

  if (!/^[a-z]{2}-[A-Z]{2}-[A-Za-z]+Neural$/.test(voix)) {
    throw new Error("Voix refusée : un nom de voix neuronale Azure (xx-YY-NomNeural).");
  }
  if (!/^[+-]?\d{1,3}%$/.test(debit)) {
    throw new Error("Débit refusé : un pourcentage signé, ex. -3%.");
  }

  // La marque d'abord : son phonème (g doux) prime sur la graphie du dictionnaire, prévue pour les autres voix.
  const corps = baliserPrononciation(
    baliserMarque(
      segmenter(texte)
        .map((segment) => ("balise" in segment ? segment.balise : echapper(segment.texte)))
        .join(""),
    ),
    langue,
  );

  return (
    `<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" ` +
    `xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="${langue}">` +
    `<voice name="${voix}"><lang xml:lang="${langue}"><prosody rate="${debit}">` +
    corps +
    `</prosody></lang></voice></speak>`
  );
}


/**
 * Synthétise un texte en MP3 (octets). Lit `AZURE_SPEECH_KEY` et
 * `AZURE_SPEECH_REGION` ; refuse sans elles, avant tout appel.
 */
export async function synthetiser(texte, options = {}, { env = process.env, fetchImpl = fetch } = {}) {
  const cle = env.AZURE_SPEECH_KEY;
  const region = env.AZURE_SPEECH_REGION;

  if (!cle || !region) {
    throw new Error(
      "Voix off refusée : AZURE_SPEECH_KEY ou AZURE_SPEECH_REGION absente (lancer avec node --env-file=.env).",
    );
  }
  if (!/^[a-z0-9]+$/.test(region)) {
    throw new Error("Région refusée : un identifiant de région Azure (minuscules et chiffres).");
  }

  const ssml = construireSsml(texte, options);
  let reponse;

  try {
    reponse = await fetchImpl(`https://${region}.tts.speech.microsoft.com/cognitiveservices/v1`, {
      method: "POST",
      headers: {
        "Ocp-Apim-Subscription-Key": cle,
        "Content-Type": "application/ssml+xml",
        "X-Microsoft-OutputFormat": FORMAT_SORTIE,
        "User-Agent": "gestorent-videos-voix",
      },
      body: ssml,
    });
  } catch {
    // ⛔ L'erreur d'origine n'est ni recopiée ni chaînée : elle pourrait porter l'en-tête.
    throw new Error("Voix off : échec réseau vers Azure Speech.");
  }

  if (!reponse.ok) {
    // Le corps n'est pas lu : il pourrait faire écho à la requête.
    throw new Error(`Voix off : Azure Speech a répondu HTTP ${reponse.status}.`);
  }

  return Buffer.from(await reponse.arrayBuffer());
}

async function principal(argv) {
  const opt = (nom) => {
    const i = argv.indexOf(nom);
    return i >= 0 ? argv[i + 1] : undefined;
  };
  const avecValeur = new Set(["--langue", "--voix", "--debit"]);
  const positionnels = argv.filter((a, i) => !avecValeur.has(a) && !avecValeur.has(argv[i - 1]));
  const [source, sortie] = positionnels;

  if (!source || !sortie) {
    throw new Error("Usage : node --env-file=.env outils/voix/voix.mjs <texte.txt> <sortie.mp3> [--langue de] [--voix xx-YY-NomNeural] [--debit -3%]");
  }

  const cible = resolve(sortie);
  const octets = await synthetiser(readFileSync(source, "utf8"), {
    langue: opt("--langue"),
    voix: opt("--voix"),
    debit: opt("--debit"),
  });
  writeFileSync(cible, octets);
  console.log(`OK ${cible} (${Math.round(octets.length / 1024)} Ko)`);
}

/** N'exécute que lancé directement — même garde que `check-claude-md.mts`. */
function lanceDirectement() {
  const argv = process.argv[1];

  if (argv === undefined) {
    return false;
  }
  try {
    return realpathSync(argv) === realpathSync(fileURLToPath(import.meta.url));
  } catch {
    return false;
  }
}

if (lanceDirectement()) {
  principal(process.argv.slice(2)).catch((erreur) => {
    console.error(erreur instanceof Error ? erreur.message : "Voix off : échec.");
    process.exitCode = 1;
  });
}
