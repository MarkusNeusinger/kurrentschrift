### Fixed

- **The quiz no longer hides its question behind the header.** In a low window,
  such as a 1366×768 laptop or a 1024×768 tablet, „Quiz starten“ left the page
  scrolled down, with the score and „beenden“ behind the sticky header and, in
  the lowest windows, the asked letter too. Setup, round and results share one
  path, so the scroll reset of a page change never reached them; each now opens
  at its top, also after „Weiter üben“ and „Einstellungen ändern“. In still
  lower windows a wrong answer brought it back: the browser centred the focused
  „Weiter“ button, which pushed the two compared forms out of sight and left the
  next letter there. The page now moves only as far as „Weiter“ needs and goes
  back for the next question; a double click no longer carries over to the
  button that slides under it.
