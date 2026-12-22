import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import catalog from '../../resume.json';
import { getResume } from '../src/lib/resume';

describe('localized resume', () => {
	it('selects the Spanish profile for /es/ and keeps job facts aligned', () => {
		const en = getResume('en');
		const es = getResume('es');
		assert.equal(es.personalInfo.summary, catalog.profiles.espanol.summary);
		assert.deepEqual(
			es.experience.map(({ company, title }) => [company, title]),
			en.experience.map(({ company, title }) => [company, title]),
		);
	});
});
