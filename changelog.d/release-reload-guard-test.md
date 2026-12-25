### Added

- **The guard that re-arms the automatic reload has its own tests.**
  `ReleaseReloadGuard` decides when a tab may heal itself again after the next
  deploy. Until now only `RouteError.test.tsx` reached it, mostly through two
  long tests that hold many rules at once. The new file tests one rule at a
  time, among them that the root's guard stands down below the workbench layer
  and that the layer's own guard releases there. It also closes a real gap:
  moving the root's guard out of the Suspense boundary, so that it releases
  while a page's chunk is still loading, broke no test before.
