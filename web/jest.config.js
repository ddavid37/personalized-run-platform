module.exports = {
  testEnvironment: "jsdom",
  moduleNameMapper: { "\\.css$": "<rootDir>/src/test/styleMock.js" },
  setupFilesAfterEnv: ["<rootDir>/src/test/setup.js"],
};
