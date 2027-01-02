// One written word, cut out of its strip by the browser, with its path on top.
//
// An SVG whose window is the word's place on the strip: the picture is the
// whole strip, so every word of a strip shares one download, and the stored
// path lies in the strip's own pixels and needs no shift of its own.

import { Box } from '@mui/material';
import type { SxProps, Theme } from '@mui/material/styles';

import type { EigenhandBahn } from '@/sections/admin/eigenhand/pfadBahnen';
import { STRIP_PICTURE_EDGE } from '@/sections/admin/eigenhand/stripTraceFrame';
import { PathOverlay } from '@/sections/admin/shell/PathOverlay';
import type { Stroke } from '@/sections/admin/shell/pathOverlay';

import { windowOf, type OwnWord } from './ownWords';

/** What lies over the ink: nothing, the path as a line, or the path as a
 * movement with its order, direction and lifts. */
export type PathLayer = 'none' | 'line' | 'order';

// What one pixel of the strip measures on screen decides how small the arrows
// and numbers may get. The tile and the dialog are both near this, and the
// decorations only need the right order of magnitude.
const SCREEN_PER_STRIP_PX = 0.5;

export function WordPicture({
  word,
  url,
  paths,
  layer,
  label,
  sx,
}: {
  word: OwnWord;
  url: string;
  paths: EigenhandBahn[] | null;
  layer: PathLayer;
  /** The picture's name; without one it is decoration beside a text that
   * already says everything. */
  label?: string;
  sx?: SxProps<Theme>;
}) {
  const [x, y, width, height] = windowOf(word);
  const drawn =
    layer === 'none' || word.held || word.rect === null
      ? []
      : (paths ?? []).filter((path) => path.box_index === word.boxIndex);
  return (
    <Box
      component="svg"
      viewBox={`${x} ${y} ${width} ${height}`}
      role={label ? 'img' : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
      sx={sx}
    >
      {/* A second window of the same size, because an SVG clips at its own box
          and not at its `viewBox`: where the box is wider than the word, the
          neighbours on the strip would stand there too. */}
      <svg x={x} y={y} width={width} height={height} viewBox={`${x} ${y} ${width} ${height}`}>
        <image
          href={url}
          x={STRIP_PICTURE_EDGE}
          y={STRIP_PICTURE_EDGE}
          width={word.stripWidth}
          height={word.stripHeight}
        />
        {drawn.map((path) => {
          const { tx, ty, baseline_row } = path.registration_px;
          return (
            <g key={path.box_index} transform={`matrix(${path.xh_px} 0 0 ${-path.xh_px} ${tx} ${baseline_row + ty})`}>
              <PathOverlay
                strokes={path.strokes as Stroke[]}
                unit={1 / (SCREEN_PER_STRIP_PX * path.xh_px)}
                detail={layer === 'order'}
                showIndex={layer === 'order'}
              />
            </g>
          );
        })}
      </svg>
    </Box>
  );
}
