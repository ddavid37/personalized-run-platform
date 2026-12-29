module.exports = (api) => {
  // Only "development" gets the dev JSX runtime (better warnings). Builds and tests use the normal one.
  const dev = api.env("development");
  return {
    presets: [
      ["@babel/preset-env", { targets: "defaults" }],
      ["@babel/preset-react", { runtime: "automatic", development: dev }],
    ],
  };
};
