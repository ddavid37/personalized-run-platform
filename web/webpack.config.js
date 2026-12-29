const path = require("path");
const HtmlWebpackPlugin = require("html-webpack-plugin");
const MiniCssExtractPlugin = require("mini-css-extract-plugin");
const webpack = require("webpack");

module.exports = (env, argv) => {
  const prod = argv.mode === "production";
  // DEMO=1 builds a static demo with an in-browser fake API (no backend needed).
  const demo = process.env.DEMO === "1";
  return {
    entry: "./src/index.jsx",
    output: {
      // The production build is served by the Lambda function from backend/static.
      path: demo ? path.resolve(__dirname, "dist-demo") : path.resolve(__dirname, "../backend/static"),
      filename: prod ? "assets/[name].[contenthash:8].js" : "assets/[name].js",
      chunkFilename: prod ? "assets/[name].[contenthash:8].js" : "assets/[name].js",
      publicPath: demo ? "auto" : "/", // demo: paths relative to the files, so it works from any folder
      clean: true,
    },
    resolve: { extensions: [".js", ".jsx"] },
    module: {
      rules: [
        { test: /\.jsx?$/, exclude: /node_modules/, use: "babel-loader" },
        { test: /\.css$/, use: [prod ? MiniCssExtractPlugin.loader : "style-loader", "css-loader"] },
        { test: /\.(woff2?|ttf|eot)$/, type: "asset/resource", generator: { filename: "assets/fonts/[name].[contenthash:8][ext]" } },
      ],
    },
    plugins: [
      new HtmlWebpackPlugin({ template: "./public/index.html" }),
      new webpack.DefinePlugin({ "process.env.DEMO": JSON.stringify(demo ? "1" : "") }),
      ...(prod ? [new MiniCssExtractPlugin({ filename: "assets/[name].[contenthash:8].css" })] : []),
    ],
    // Split React into its own long-cached vendor chunk.
    optimization: {
      splitChunks: { chunks: "all" },
      // Known issue (Dec 2026): with terser "compress" on, the React 19.3 build renders a blank page
      // (no error). Mangling still shrinks the code. Try removing this after the next webpack update.
      minimizeOptions: { javascript: { compress: false } },
    },
    devtool: prod ? "source-map" : "eval-cheap-module-source-map",
    devServer: {
      port: 3000,
      historyApiFallback: true,
      proxy: [{ context: ["/api"], target: "http://localhost:8787" }],
    },
    performance: { hints: prod ? "warning" : false },
  };
};
