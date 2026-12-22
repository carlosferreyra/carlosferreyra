import catalog from '../../../resume.json';
import type { Dictionary } from './types';

export const en: Dictionary = {
	nav: {
		about: 'About',
		skills: 'Skills',
		experience: 'Experience',
		projects: 'Projects',
		certifications: 'Certifications',
		contact: 'Contact',
	},
	hero: {
		prompt: 'whoami',
		tagline: catalog.readme.tagline.join(' · '),
		summary: catalog.readme.summary,
		cta: {
			projects: 'View projects',
			contact: 'Get in touch',
		},
	},
	sections: {
		about: 'About',
		skills: 'Skills',
		experience: 'Experience',
		projects: 'Projects',
		certifications: 'Certifications',
		contact: 'Contact',
	},
	about: { location: 'location', education: 'education' },
	projects: {
		viewCode: 'Code',
		viewDemo: 'Demo',
		noThumbnail: 'No preview',
	},
	contact: {
		intro:
			"I'm currently open to new opportunities. Feel free to reach out to discuss collaborations or just to connect.",
	},
	footer: {
		builtWith: 'Built with Astro + Tailwind',
		rights: 'All rights reserved.',
	},
	meta: {
		skipToContent: 'Skip to content',
		menu: 'Menu',
		langLabel: 'ES',
		langSwitchTitle: 'Cambiar a Español',
		theme: {
			light: 'Light',
			system: 'System',
			dark: 'Dark',
			switchLabel: 'Current theme: {current}. Switch to {next}',
		},
	},
};
