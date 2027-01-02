import { describe, expect, it } from 'vitest';

import { paths } from '@/routes/paths';

import { adminArea, isHandArea } from './adminArea';

describe('the three admin areas', () => {
  it('opens on the written words and nowhere below them', () => {
    expect(adminArea('/admin')).toBe('words');
    expect(adminArea('/admin/')).toBe('words');
  });

  it('keeps the Bögen apart from the Vorlage', () => {
    expect(adminArea('/admin/eigenhand')).toBe('sheets');
    expect(adminArea('/admin/eigenhand/')).toBe('sheets');
    // A prefix is not a path: a later `/admin/eigenhandschriften` is not this.
    expect(adminArea('/admin/eigenhandschriften')).toBe('vorlage');
  });

  it('files everything that belongs to a teaching chart under the Vorlage', () => {
    for (const path of [paths.admin.vorlage, paths.admin.letters, paths.admin.joins, paths.admin.words]) {
      expect(adminArea(path), path).toBe('vorlage');
    }
    // The retired addresses stand in that frame until their redirect lands.
    expect(adminArea('/admin/werkbank')).toBe('vorlage');
  });

  it('says which areas are about the own hand', () => {
    expect(isHandArea('words')).toBe(true);
    expect(isHandArea('sheets')).toBe(true);
    expect(isHandArea('vorlage')).toBe(false);
  });
});
