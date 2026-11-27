// The Person node every page carries (BaseLayout.astro). Essays and playbooks point their author at it by @id.
import { LEVER_COUNT_WORD } from './levers';

export const PERSON_ID = 'https://muscatazzopardi.com/#richard';

export const person = {
  '@context': 'https://schema.org',
  '@type': 'Person',
  '@id': PERSON_ID,
  name: 'Richard Muscat Azzopardi',
  alternateName: 'Rik',
  url: 'https://muscatazzopardi.com/',
  image: 'https://muscatazzopardi.com/images/portrait.jpg',
  jobTitle: 'Fractional Chief Growth Officer',
  description: `Fractional chief growth officer for owners of established firms in the US and the UK. Starts with a Growth Levers Audit across ${LEVER_COUNT_WORD} levers of growth, then delivers the plan with the owners and their team.`,
  knowsAbout: [
    'Business growth strategy',
    'Commoditization',
    'B2B positioning',
    'Pricing power',
    'Fractional chief growth officer',
    'Growth levers',
    'AI search visibility',
  ],
  alumniOf: {
    '@type': 'CollegeOrUniversity',
    name: 'Stanford University Graduate School of Business',
  },
  memberOf: [
    { '@type': 'Organization', name: 'Vistage', url: 'https://vistage.com' },
    { '@type': 'Organization', name: 'ICOM', url: 'https://icomagencies.com' },
  ],
  affiliation: [
    { '@type': 'Organization', name: 'Switch', url: 'https://switch.com.mt', description: 'B2B brand consultancy Richard runs with his brother Ed' },
    { '@type': 'CollegeOrUniversity', name: "Northeastern University D'Amore-McKim School of Business" },
  ],
  homeLocation: { '@type': 'Place', name: 'Gozo, Malta' },
  sameAs: [
    'https://www.linkedin.com/in/richardmuscatazzopardi',
    'https://icomagencies.com/leaders/richard-muscat-azzopardi/',
  ],
};
