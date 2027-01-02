// The sentences the tile and the dialog say about one word — the same facts the
// signs show, for a reader who sees no signs, and with the day and the reason
// where there is room for them.

import { de, fmt } from '@/locales/admin';

import { germanDate, sheetNumber, type OwnWord } from './ownWords';

const t = de.admin.ownWords;

/** „Bogen 1", or the sheet's own id where it has no number. */
export function sheetName(sheet: string): string {
  const number = sheetNumber(sheet);
  return number === null ? sheet : fmt(t.sheetName, { nr: number });
}

/** „Garten, Bogen 1. Weg: Vorschlag der Maschine. Buchstaben: fehlt noch." */
export function tileLabel(word: OwnWord): string {
  const place = fmt(t.tilePlace, { wort: word.word, bogen: sheetName(word.sheet) });
  if (word.held) return `${place} ${t.filters.test}.`;
  return `${place} ${t.stepPath}: ${t.states[word.path]}. ${t.stepLetters}: ${t.states[word.letters]}.`;
}

export function pathSentence(word: OwnWord): string {
  if (word.path === 'missing') {
    if (word.skipped === 'unauthored') return t.pathMissingLetters;
    if (word.skipped === 'gave_up') return t.pathNotFound;
    if (word.skipped === 'no_geometry' || word.rect === null) return t.pathNoPlace;
    if (word.skipped !== null) return t.pathSkipped;
    return t.pathMissing;
  }
  const dated = word.path === 'hand' ? t.pathHandOn : t.pathMachineOn;
  const undated = word.path === 'hand' ? t.pathHand : t.pathMachine;
  return word.pathDate ? fmt(dated, { datum: germanDate(word.pathDate) }) : undated;
}

export const lettersSentence = (word: OwnWord): string => t.lettersSentences[word.letters];
