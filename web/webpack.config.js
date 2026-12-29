const path = require("path");
const HtmlWebpackPlugin = require("html-webpack-plugin");
const MiniCssExtractPlugin = require("mini-css-extract-plugin");

module.exports = (env, argv) => {
  const prod = argv.mode === "production";
  return {
    entry: "./src/index.jsx",
    output: {
      // The production build is served by the Lambda function from backend/static.
      path: path.resolve(__dirname, "../backend/static"),
      filename: prod ? "assets/[name].[contenthash:8].js" : "assets/[name].js",
      chunkFilename: prod ? "assets/[name].[contenthash:8].js" : "assets/[name].js",
      publicPath: "/",
      clean: true,
    },
    resolve: { extensions: [".js", ".jsx"] },
    module: {
      rules: [
        { test: /\.jsx?$/, exclude: /node_modules/, use: "babel-loader" },
        { test: /\.css$/, use: [prod ? MiniCssExtractPlugin.loader : "style-loader", "css-loader"] },
      ],
    },
    plugins: [
      new HtmlWebpackPlugin({ template: "./public/index.html" }),
      ...(prod ? [new MiniCssExtractPlugin({ filename: "assets/[name].[contenthash:8].css" })] : []),
    ],
    // Split React into its own long-cached vendor chunk.
    optimization: { splitChunks: { chunks: "all" } },
    devtool: prod ? "source-map" : "eval-cheap-module-source-map",
    devServer: {
      port: 3000,
      historyApiFallback: true,
      proxy: [{ context: ["/api"], target: "http://localhost:8787" }],
    },
    performance: { hints: prod ? "warning" : false },
  };
};
