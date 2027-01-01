// Numbers and days of /statistik, German (plan §7: „Zahlen de-DE").
//
// A day is the API's `YYYY-MM-DD` and is formatted AS THAT DAY: read at UTC
// midnight and printed in UTC, so a reader in another time zone never sees
// the neighbouring date. Which day „today" is comes from the answer too (the
// last point), never from the browser's clock — the visitors' days are the
// Plausible site's, the other tiles' UTC days (plan §10 PR 6, „Für PR 7").

const NUMBER = new Intl.NumberFormat('de-DE');
const SHORT = new Intl.DateTimeFormat('de-DE', { weekday: 'short', day: '2-digit', month: '2-digit', timeZone: 'UTC' });
const DAY_MONTH = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'long', timeZone: 'UTC' });
const LONG = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
const NUMERIC = new Intl.DateTimeFormat('de-DE', { day: '2-digit', month: '2-digit', timeZone: 'UTC' });

const atUtc = (iso: string): Date => new Date(`${iso}T00:00:00Z`);

/** 1234 → „1.234". */
export const formatCount = (n: number): string => NUMBER.format(n);
/** „Sa., 20.12." — a row of the Tageswerte table. */
export const formatDayShort = (iso: string): string => SHORT.format(atUtc(iso));
/** „20. Dezember" — the start of a range in running text. */
export const formatDayMonth = (iso: string): string => DAY_MONTH.format(atUtc(iso));
/** „20. Dezember 2026". */
export const formatDayLong = (iso: string): string => LONG.format(atUtc(iso));
/** „20.12." — the axis labels under a strip. */
export const formatDayNumeric = (iso: string): string => NUMERIC.format(atUtc(iso));
