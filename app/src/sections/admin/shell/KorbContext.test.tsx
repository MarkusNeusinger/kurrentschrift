// @vitest-environment jsdom
//
// Whose basket a task lands in. The admin opens on the written words, which
// stand beside any Vorlage — so „the open one" is no longer the answer to that
// question by itself, and a task in the wrong script's basket is one nobody
// finds again.

import { act } from 'react';
import { createRoot } from 'react-dom/client';
import type { Root } from 'react-dom/client';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { AdminCtx, type AdminState } from '@/context/adminState';
import type { SourceOut } from '@/lib/api/types';

import { KorbProvider } from './KorbContext';
import { useFileMark } from './korbState';
import type { Mark } from './model';

const listItems = vi.fn();
const createItem = vi.fn();

vi.mock('@/lib/api', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/lib/api')>()),
  listWorkItems: (...args: unknown[]) => listItems(...args),
  createWorkItem: (...args: unknown[]) => createItem(...args),
}));

const SUETTERLIN = { id: 'suetterlin-1922', style_id: 'suetterlin' } as SourceOut;
const MARK: Mark = {
  target: { kind: 'word', word: 'Garten' },
  specimen: { kind: 'strip', id: 'S0001/F01#0', word: 'Garten' },
};

function FileButton({ into }: { into?: SourceOut }) {
  const fileMark = useFileMark();
  return (
    <button type="button" onClick={() => fileMark(MARK, into)}>
      notieren
    </button>
  );
}

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
  listItems.mockResolvedValue([]);
  createItem.mockResolvedValue({});
  container = document.createElement('div');
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  vi.clearAllMocks();
});

const text = (): string => document.body.textContent ?? '';
const click = (name: string): Promise<void> =>
  act(async () => {
    const found = [...document.body.querySelectorAll('button')].find((b) => b.textContent?.trim() === name);
    if (!found) throw new Error(`no button „${name}"`);
    found.click();
  });

async function mount(sourceId: string, into?: SourceOut): Promise<void> {
  await act(async () => {
    root.render(
      <MemoryRouter>
        <AdminCtx.Provider value={{ sourceId, openWizard: () => {} } as unknown as AdminState}>
          <KorbProvider>
            <FileButton into={into} />
          </KorbProvider>
        </AdminCtx.Provider>
      </MemoryRouter>,
    );
  });
  await click('notieren');
}

describe('the basket a task is filed in', () => {
  it('is that of the script the word was written in, and the dialog says so', async () => {
    await mount('loth-1866', SUETTERLIN);
    expect(text()).toContain('Kommt in den Korb der Vorlage Sütterlin · suetterlin-1922.');
    await click('In den Korb legen');
    expect(createItem.mock.lastCall?.[0]).toBe('suetterlin-1922');
  });

  it('is the open one without a word about it, where that is the right one', async () => {
    await mount('suetterlin-1922', SUETTERLIN);
    expect(text()).not.toContain('Kommt in den Korb');
    await click('In den Korb legen');
    expect(createItem.mock.lastCall?.[0]).toBe('suetterlin-1922');
  });

  it('is the open one for everything a Vorlage shows itself', async () => {
    await mount('loth-1866');
    expect(text()).not.toContain('Kommt in den Korb');
    await click('In den Korb legen');
    expect(createItem.mock.lastCall?.[0]).toBe('loth-1866');
  });
});

it('waits for a waking API as long as the Vorlage does, and not again after a filing', async () => {
  await mount('suetterlin-1922');
  expect(listItems.mock.lastCall?.[2]).toEqual({ retries: 8 });
  await click('In den Korb legen');
  expect(listItems.mock.lastCall?.[2]).toEqual({ retries: 1 });
});
