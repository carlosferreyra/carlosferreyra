export type Locale = 'en' | 'es';

export type Dictionary = {
	nav: {
		about: string;
		skills: string;
		experience: string;
		projects: string;
		certifications: string;
		contact: string;
	};
	hero: {
		prompt: string;
		tagline: string;
		summary: string;
		cta: { projects: string; contact: string };
	};
	sections: {
		about: string;
		skills: string;
		experience: string;
		projects: string;
		certifications: string;
		contact: string;
	};
	about: { location: string; education: string };
	projects: {
		viewCode: string;
		viewDemo: string;
		noThumbnail: string;
	};
	contact: {
		intro: string;
	};
	footer: {
		builtWith: string;
		rights: string;
	};
	meta: {
		skipToContent: string;
		menu: string;
		langLabel: string;
		langSwitchTitle: string;
		theme: {
			light: string;
			system: string;
			dark: string;
			switchLabel: string;
		};
	};
};
