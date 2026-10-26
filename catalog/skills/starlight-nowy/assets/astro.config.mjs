// skill: starlight-nowy · danaco-id: danaco-id-1107 · program: starlight-nowy · plik: assets/astro.config.mjs
// Portal po polsku w podkatalogu /system, pasek boczny w układzie Diátaxis, kolory marki z marka.css.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
	site: 'https://dokumentacja.klient.pl',
	base: '/system',
	integrations: [
		starlight({
			title: 'System zamówień – dokumentacja',
			defaultLocale: 'root',
			locales: { root: { label: 'Polski', lang: 'pl' } },
			customCss: ['./src/styles/marka.css'],
			sidebar: [
				{ label: 'Samouczki', items: [{ autogenerate: { directory: 'samouczki' } }] },
				{ label: 'Poradniki', items: [{ autogenerate: { directory: 'poradniki' } }] },
				{ label: 'Wyjaśnienia', items: [{ autogenerate: { directory: 'wyjasnienia' } }] },
				{ label: 'Dokumentacja techniczna', items: [{ autogenerate: { directory: 'dokumentacja' } }] },
			],
		}),
	],
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `starlight-nowy` · danaco-id-1107 · plik `assets/astro.config.mjs`
