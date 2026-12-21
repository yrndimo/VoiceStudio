/** Injected by electron.vite.config.ts (main + preload) from the root package.json. */
declare const __APP_VERSION__: string;
/** `owner/name` of the GitHub repository whose releases this build updates from. */
declare const __UPDATE_REPOSITORY__: string;
declare const __BUILD_COMMIT__: string;
declare const __DISTRIBUTION_TARGET__: string;
/** The Mac App Store build's shared group container id; empty in other builds. */
declare const __MAS_APP_GROUP__: string;

declare module '*.lock?raw' {
  const content: string;
  export default content;
}
