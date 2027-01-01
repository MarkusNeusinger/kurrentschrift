// The two halves of boot-smoke.mjs that need no browser: what it expects of a
// page, and when it calls a page broken. The browser half proves itself on every
// CI run (the app-image job), where a healthy build must come out green.

import { describe, expect, it } from 'vitest';

import { seo } from '@/locales/de/seo';
import { paths } from '@/routes/paths';

import { expectedPages, judge } from './boot-smoke.mjs';

const pages = expectedPages();

describe('expectedPages', () => {
  it('covers every public route plus an address that is no page', () => {
    const publicPaths = Object.values(paths).filter((v) => typeof v === 'string');
    expect(pages.map((p) => p.route).sort()).toEqual([...publicPaths, '/gibt-es-nicht'].sort());
  });

  it('reads back the very titles the app sets', () => {
    // Through the prerender's escaping: „Übungsblatt Sütterlin & Kurrent …"
    // stands there as `&amp;`, while document.title holds the plain character.
    const { routeError: _never, ...expected } = seo;
    expect(pages.map((p) => p.title).sort()).toEqual(Object.values(expected).map((e) => e.title).sort());
    for (const { h1 } of pages) expect(h1).not.toMatch(/[<>]|&\w+;/);
  });
});

describe('judge', () => {
  const page = { route: '/tafel', title: 'Tafel · x', h1: 'Schreibtafel' };
  const booted = {
    status: 200,
    title: page.title,
    h1: page.h1,
    text: 'Schreibtafel …',
    exceptions: [],
    failedFiles: [],
    blocked: [],
    lost: null,
  };

  it('passes a page that shows its own title and h1', () => {
    expect(judge(page, booted)).toEqual([]);
  });

  it('fails the empty shell, also on the page whose title the shell carries', () => {
    const shell = { ...booted, h1: null, text: '' };
    expect(judge(page, shell)).toHaveLength(2);
  });

  it('fails the route error page, which has a header, a text and an h1 of its own', () => {
    const crashed = { ...booted, title: seo.routeError.title, h1: 'Da ist etwas schiefgegangen' };
    expect(judge(page, crashed)).toHaveLength(2);
  });

  it('fails a page that looks right but threw, lost a file or was not answered with 200', () => {
    expect(judge(page, { ...booted, exceptions: ['Error: x'] })).toEqual(['uncaught exception: Error: x']);
    expect(judge(page, { ...booted, failedFiles: ['HTTP 404 /assets/x.js'] })).toHaveLength(1);
    expect(judge(page, { ...booted, status: 500 })).toEqual(['answered HTTP 500']);
    expect(judge(page, { ...booted, status: null })).toEqual(['no answer']);
  });

  it('fails a page whose styles the CSP blocked, or that was lost after it looked right', () => {
    expect(judge(page, { ...booted, blocked: ['Applying inline style …'] })).toHaveLength(1);
    expect(judge(page, { ...booted, lost: 'the page crashed' })).toEqual(['the page crashed']);
  });

  it('excuses the quiz from its h1 only while the API is refused, and never a wrong h1', () => {
    const quiz = { route: '/quiz', title: 'Quiz · x', h1: 'Lese-Quiz' };
    const waiting = { ...booted, title: quiz.title, h1: null, text: 'Vorlage wird geladen' };
    expect(judge(quiz, waiting, { api: false })).toEqual([]);
    expect(judge(quiz, waiting, { api: true })).toHaveLength(1);
    expect(judge(quiz, { ...waiting, h1: 'Da ist etwas schiefgegangen' }, { api: false })).toHaveLength(1);
    expect(judge(page, { ...booted, h1: null }, { api: false })).toHaveLength(1);
  });
});
