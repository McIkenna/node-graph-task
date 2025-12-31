export default {
  testEnvironment: 'node',
  transform: {
    // '^.+\\.js$': 'babel-jest'
  },
  verbose: true,
  moduleNameMapper: {
    '^(\\.{1,2}/.*)\\.js$': '$1'
  },
  testMatch: ['**/__tests__/**/*.js', '**/?(*.)+(spec|test).js', '/tests/.*\\.test\\.js$'],
  collectCoverage: true,
  reporters: [
    'default',
    ['jest-ctrf-json-reporter', { outputFile: 'verifier/ctrf.json' }]
  ]
  
};
