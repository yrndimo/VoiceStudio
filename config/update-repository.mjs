/**
 * The GitHub repository a packaged build checks and downloads its updates from.
 *
 * Read once at build time and baked into the app, so a fork can ship installers
 * that follow its own releases instead of silently replacing itself with the
 * upstream build (a fork's changes would otherwise vanish on the next update).
 *
 * `VOICESTUDIO_UPDATE_REPOSITORY`:
 *   unset or empty -> `debpalash/VoiceStudio`, the upstream releases
 *   `owner/name`   -> that repository's GitHub Releases
 *   `none`         -> no update feed: the build cannot update itself
 */
export const DEFAULT_UPDATE_REPOSITORY = 'debpalash/VoiceStudio';

// GitHub owner: alphanumerics and single inner hyphens. Repository: letters,
// digits, `.`, `-`, `_`, but never `.` or `..` alone.
const OWNER = /^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$/;
const NAME = /^[A-Za-z0-9._-]{1,100}$/;

export function updateRepository(env = process.env) {
  const raw = String(env.VOICESTUDIO_UPDATE_REPOSITORY ?? '').trim();
  if (!raw) return DEFAULT_UPDATE_REPOSITORY;
  if (raw.toLowerCase() === 'none') return null;
  const parts = raw.split('/');
  if (parts.length !== 2 || !OWNER.test(parts[0]) || !NAME.test(parts[1]) || /^\.{1,2}$/.test(parts[1])) {
    throw new Error(
      `VOICESTUDIO_UPDATE_REPOSITORY must be "owner/name" or "none", got ${JSON.stringify(raw)}`,
    );
  }
  return raw;
}
