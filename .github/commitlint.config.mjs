// Conventional Commits, with the project's types (see docs/conventions/commits.md).
export default {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [2, 'always', ['results', 'data', 'proof', 'feat', 'docs', 'site', 'fix', 'review', 'ci', 'chore']],
    'header-max-length': [2, 'always', 72],
    'subject-case': [2, 'always', 'lower-case'],
    'trailer-exists': [2, 'always', 'Assisted-by:'],
  },
};
