### Security

- **The dev server answers on the own machine only.** `npm run dev` and
  `npm run preview` listened on every network interface, and a dev bundle
  carries `VITE_ADMIN_TOKEN`: any device that reached the machine could read
  the admin token from it. `npm run dev -- --host` opens a single run on
  purpose.
