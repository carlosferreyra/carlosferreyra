import portfolio from '@data/github-portfolio.json';
import type { Locale } from '~/i18n/types';
import catalog from '../../../resume.json';

const SITE_URL = 'https://carlosferreyra.com.ar';

type Labeled = { labels: string[] };
const select = <T extends Labeled>(items: T[], label: string): Omit<T, 'labels'>[] =>
	items.filter((item) => item.labels.includes(label)).map(({ labels: _labels, ...item }) => item);

export type Link = { id: string; label: string; url: string };
export type Project = {
	name: string;
	nameWithOwner?: string;
	owner?: string;
	description: string;
	url?: string;
	demo?: string;
	thumbnail?: string;
	tags?: string[];
	stars?: number;
	pushedAt?: string;
	updatedAt?: string;
	primaryLanguage?: string;
};
export type Experience = { title: string; company: string; period: string; highlights: string[] };
export type Education = {
	degree: string;
	institution: string;
	location: string;
	period: string;
	highlights: string[];
};
export type Certification = { name: string; year: number; url: string };
export type SkillGroup = { category: string; items: string[] };

const nested = <T extends Labeled & { highlights: Array<Labeled & { text: string }> }>(
	items: T[],
	label: string
) =>
	select(items, label).map((item) => ({
		...item,
		highlights: item.highlights
			.filter((highlight) => highlight.labels.includes(label))
			.map((highlight) => highlight.text),
	}));

function resolve(label: 'default' | 'espanol') {
	const profile = catalog.profiles[label];
	return {
		personalInfo: { ...catalog.personalInfo, title: profile.title, summary: profile.summary },
		githubUsername: catalog.githubUsername,
		// The site does not link to itself.
		links: select(catalog.links, label).filter((link) => link.url !== SITE_URL) as Link[],
		skills: select(catalog.skills, label) as SkillGroup[],
		experience: nested(catalog.experience, label) as Experience[],
		education: nested(catalog.education, label) as Education[],
		certifications: select(catalog.certifications, label) as Certification[],
		projects: portfolio.projects as Project[],
	};
}

const resumes = { en: resolve('default'), es: resolve('espanol') };

export type Resume = ReturnType<typeof resolve>;

export function getResume(locale: Locale): Resume {
	return resumes[locale];
}

export const portfolioTopic: string = portfolio.topic;
