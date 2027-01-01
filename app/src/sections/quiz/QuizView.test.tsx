// @vitest-environment jsdom
//
// The quiz keeps what it asks out from behind the sticky header. Two things
// pushed it there in a low window (UX walkthrough 2027-01-01, D1): setup, play
// and results share the path /quiz, so the router's scroll reset never fires
// between them and „Quiz starten“ left the page scrolled down; and focusing
// „Weiter“ after a miss let the browser centre it, which hid the two compared
// forms and then the next question.
//
// The round is played through the real engine and the real panels. Only the
// network and the question card (which draws from it) are stood in for, plus
// what jsdom lacks: `matchMedia` and scrolling that moves the page.

import { act } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import type { Mock, MockInstance } from 'vitest';

import type { BboxStatusOut, GlyphSummary, SourceOut } from '@/lib/api';
import { de } from '@/locales';

import { QuizView } from './QuizView';
import { AUTO_ADVANCE_MS } from './useQuizEngine';

vi.mock('@/lib/api', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/lib/api')>()),
  // No answer: the engine keeps its bundled word bank.
  getQuizWords: () => new Promise(() => {}),
}));

vi.mock('@/sections/quiz/useQuizSource', () => {
  const keys = ['a', 'b', 'd', 'e', 'n'];
  const data = {
    source: { id: 'suetterlin-1922' } as SourceOut,
    bboxesByKey: Object.fromEntries(keys.map((key) => [key, { glyph_key: key, locked: true } as BboxStatusOut])),
    glyphsByKey: Object.fromEntries(keys.map((key) => [key, { glyph_key: key, has_data: true } as GlyphSummary])),
    loadError: null,
    waking: false,
  };
  return { useQuizSource: () => data };
});

vi.mock('@/sections/quiz/QuestionVisual', () => ({
  QuestionVisual: ({ question }: { question: { key: string } }) => <i data-asked={question.key} />,
}));

vi.mock('@/components/WrittenGlyph', () => ({ WrittenGlyph: () => null }));

/** How far the visitor has scrolled when they click. */
const SCROLLED = 131;

/** How far the page moves to bring „Weiter“ in from below the fold. */
const GIVES_WAY = 100;

let reducedMotion: boolean;
let byKeyboard: boolean;
let host: HTMLDivElement;
let root: Root;
let scrollIntoView: Mock<() => void>;
let focus: MockInstance<HTMLElement['focus']>;

const buttons = () => [...host.querySelectorAll<HTMLButtonElement>('main button')];
const button = (label: string) => {
  const found = buttons().find((b) => b.textContent?.includes(label));
  if (!found) throw new Error(`no button „${label}“ on this panel`);
  return found;
};
const answers = () => buttons().filter((b) => /^[a-z]$/i.test(b.textContent ?? ''));
const asked = () => host.querySelector<HTMLElement>('[data-asked]')?.dataset.asked;
const rightAnswer = () => answers().find((b) => b.textContent === asked())!;
const wrongAnswer = () => answers().find((b) => b.textContent !== asked())!;

const click = (target: HTMLButtonElement) => act(() => target.click());
/** The second click of a double click: `detail` counts them. */
const clickAgain = (target: HTMLButtonElement) =>
  act(() => target.dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 2 })));
function clickScrolledDown(target: HTMLButtonElement) {
  window.scrollY = SCROLLED;
  click(target);
}

function openQuiz() {
  act(() =>
    root.render(
      <MemoryRouter initialEntries={['/quiz']}>
        <QuizView />
      </MemoryRouter>,
    ),
  );
}
/** The five letters above spell no word of the bank, so the rounds ask letters. */
function openLetterQuiz() {
  openQuiz();
  click(button(de.quiz.setup.modeLetters));
}

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  // Without the auto-advance every step is a click.
  reducedMotion = true;
  vi.stubGlobal('matchMedia', (query: string) => ({
    matches: reducedMotion && query.includes('reduce'),
    addEventListener: () => {},
    removeEventListener: () => {},
  }));
  vi.stubGlobal('scrollY', 0);
  vi.stubGlobal('scrollTo', (_x: number, y: number) => {
    window.scrollY = y;
  });
  scrollIntoView = vi.fn(() => {
    window.scrollY += GIVES_WAY;
  });
  Element.prototype.scrollIntoView = scrollIntoView;
  // jsdom calls every focus visible; a browser does so after a key only.
  byKeyboard = false;
  const matches = Element.prototype.matches;
  vi.spyOn(Element.prototype, 'matches').mockImplementation(function (this: Element, selector: string) {
    return selector === ':focus-visible' ? byKeyboard && this === document.activeElement : matches.call(this, selector);
  });
  focus = vi.spyOn(HTMLElement.prototype, 'focus');
  host = document.createElement('div');
  document.body.appendChild(host);
  root = createRoot(host);
});

afterEach(() => {
  act(() => root.unmount());
  host.remove();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  Reflect.deleteProperty(Element.prototype, 'scrollIntoView');
});

it('opens on whole words, with single letters one click away', () => {
  openQuiz();
  expect(button(de.quiz.setup.modeWords).getAttribute('aria-pressed')).toBe('true');
  expect(button(de.quiz.setup.modeLetters).getAttribute('aria-pressed')).toBe('false');
  expect(host.textContent).toContain(de.quiz.setup.noWords);
});

it('opens every panel at its top, whichever button leads there', () => {
  openLetterQuiz();
  clickScrolledDown(button(de.quiz.setup.start));
  expect(button(de.quiz.play.quit)).toBeTruthy();
  expect(window.scrollY).toBe(0);

  click(answers()[0]);
  clickScrolledDown(button(de.quiz.play.quit));
  expect(host.textContent).toContain(de.quiz.results.heading);
  expect(window.scrollY).toBe(0);

  clickScrolledDown(button(de.quiz.results.replay));
  expect(button(de.quiz.play.quit)).toBeTruthy();
  expect(window.scrollY).toBe(0);

  click(answers()[0]);
  click(button(de.quiz.play.quit));
  clickScrolledDown(button(de.quiz.results.settings));
  expect(button(de.quiz.setup.start)).toBeTruthy();
  expect(window.scrollY).toBe(0);
});

it('gives way for „Weiter“ only as far as it must, and the next question takes that back', () => {
  openLetterQuiz();
  click(button(de.quiz.setup.start));

  clickScrolledDown(wrongAnswer());
  const next = button(de.quiz.play.next);
  expect(document.activeElement).toBe(next);
  expect(focus).toHaveBeenLastCalledWith({ preventScroll: true });
  expect(scrollIntoView).toHaveBeenCalledExactlyOnceWith({ block: 'nearest' });
  expect(scrollIntoView.mock.contexts[0]).toBe(next);
  expect(window.scrollY).toBe(SCROLLED + GIVES_WAY);

  // Not to the top: the position the learner read the last question at.
  click(next);
  expect(answers()).toHaveLength(4);
  expect(document.activeElement).toBe(answers()[0]);
  expect(focus).toHaveBeenLastCalledWith({ preventScroll: true });
  expect(window.scrollY).toBe(SCROLLED);

  // Scrolled up to read the comparison: „Weiter“ must not push down again.
  click(wrongAnswer());
  window.scrollY = 20;
  click(button(de.quiz.play.next));
  expect(window.scrollY).toBe(20);
});

it('leaves the page where the learner has it when a correct pick moves the round on', () => {
  reducedMotion = false;
  vi.useFakeTimers();
  openLetterQuiz();
  click(button(de.quiz.setup.start));
  // A miss first: the position it remembers must not leak into a later advance.
  clickScrolledDown(wrongAnswer());
  click(button(de.quiz.play.next));

  window.scrollY = SCROLLED + 50;
  click(rightAnswer());
  act(() => vi.advanceTimersByTime(AUTO_ADVANCE_MS));
  expect(rightAnswer().disabled).toBe(false);
  expect(window.scrollY).toBe(SCROLLED + 50);
});

it('shows a keyboard user the answer that Enter would pick', () => {
  openLetterQuiz();
  click(button(de.quiz.setup.start));
  byKeyboard = true;
  click(wrongAnswer());
  click(button(de.quiz.play.next));
  expect(document.activeElement).toBe(answers()[0]);
  expect(scrollIntoView).toHaveBeenCalledTimes(2);
  expect(scrollIntoView.mock.contexts[1]).toBe(answers()[0]);
  expect(scrollIntoView).toHaveBeenLastCalledWith({ block: 'nearest' });
});

it('ignores the second half of a double click, which lands on what slid under it', () => {
  openLetterQuiz();
  click(button(de.quiz.setup.start));

  click(wrongAnswer());
  const missed = asked();
  clickAgain(button(de.quiz.play.next));
  expect(asked()).toBe(missed);
  expect(button(de.quiz.play.next)).toBeTruthy();

  click(button(de.quiz.play.next));
  clickAgain(answers()[0]);
  expect(answers().every((b) => !b.disabled)).toBe(true);
});
