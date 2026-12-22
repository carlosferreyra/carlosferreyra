import type { Dictionary } from './types';

export const es: Dictionary = {
	nav: {
		about: 'Sobre mí',
		skills: 'Skills',
		experience: 'Experiencia',
		projects: 'Proyectos',
		certifications: 'Certificaciones',
		contact: 'Contacto',
	},
	hero: {
		prompt: 'whoami',
		// Spanish version of `readme.tagline` and `readme.summary` in resume.json.
		tagline: 'Rust y Python · CLIs · Automatización de infraestructura',
		summary:
			'Desarrollo herramientas de línea de comandos y automatizo flujos de desarrollo e infraestructura con Rust y Python.',
		cta: {
			projects: 'Ver proyectos',
			contact: 'Contactame',
		},
	},
	sections: {
		about: 'Sobre mí',
		skills: 'Skills',
		experience: 'Experiencia',
		projects: 'Proyectos',
		certifications: 'Certificaciones',
		contact: 'Contacto',
	},
	about: { location: 'ubicación', education: 'educación' },
	projects: {
		viewCode: 'Código',
		viewDemo: 'Demo',
		noThumbnail: 'Sin preview',
	},
	contact: {
		intro:
			'Estoy abierto a nuevas oportunidades. Escribime para conversar sobre colaboraciones o simplemente para conectar.',
	},
	footer: {
		builtWith: 'Construido con Astro + Tailwind',
		rights: 'Todos los derechos reservados.',
	},
	meta: {
		skipToContent: 'Ir al contenido',
		menu: 'Menú',
		langLabel: 'EN',
		langSwitchTitle: 'Switch to English',
		theme: {
			light: 'Claro',
			system: 'Sistema',
			dark: 'Oscuro',
			switchLabel: 'Tema actual: {current}. Cambiar a {next}',
		},
	},
};
