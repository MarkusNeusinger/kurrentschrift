// A path over a strip's picture: the point a path names as pixel 10 has to lie
// in the MIDDLE of the picture's pixel 10. Half a pixel is nothing to look at,
// but the editor stores what the pen points at, so the same half pixel would
// stand in every hand-drawn path. Its own test is in `StripTraceEditor.test`.

import { renderToStaticMarkup } from 'react-dom/server';
import { expect, it } from 'vitest';

import type { EigenhandBahn } from '@/sections/admin/eigenhand/pfadBahnen';
import { PfadLayer } from '@/sections/admin/eigenhand/PfadLayer';
import type { OwnWord } from '@/sections/admin/own-words/ownWords';
import { WordPicture } from '@/sections/admin/own-words/WordPicture';

const WORD = {
  boxIndex: 0,
  rect: [120, 30, 320, 190],
  stripWidth: 600,
  stripHeight: 200,
  held: false,
} as unknown as OwnWord;

const PATH = {
  box_index: 0,
  strokes: [
    [
      [0, 0],
      [1, 1],
    ],
  ],
  registration_px: { tx: 140, ty: 4, baseline_row: 150 },
  xh_px: 40,
} as unknown as EigenhandBahn;

it('reads a strip picture by the middle of its pixels', () => {
  const layer = renderToStaticMarkup(
    <PfadLayer pfade={[PATH]} widthPx={200} heightPx={160} zoom={1} originX={120} originY={30} />,
  );
  // The layer has the picture's size and starts at the edge of its first pixel.
  expect(layer).toContain('viewBox="-0.5 -0.5 200 160"');
  expect(layer).toContain('matrix(40 0 0 -40 20 124)');

  const word = renderToStaticMarkup(<WordPicture word={WORD} url="blob:strip" paths={[PATH]} layer="line" />);
  expect(word).toContain('<image href="blob:strip" x="-0.5" y="-0.5" width="600" height="200"');
  expect(word).toContain('matrix(40 0 0 -40 140 154)');
});
