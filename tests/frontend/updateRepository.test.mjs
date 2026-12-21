// Which GitHub repository a packaged build updates from (a fork must not follow upstream).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DEFAULT_UPDATE_REPOSITORY, updateRepository } from '../../config/update-repository.mjs';

test('builds follow the upstream releases unless told otherwise', () => {
  assert.equal(updateRepository({}), DEFAULT_UPDATE_REPOSITORY);
  assert.equal(updateRepository({ VOICESTUDIO_UPDATE_REPOSITORY: '  ' }), DEFAULT_UPDATE_REPOSITORY);
});

test('a fork names its own repository', () => {
  assert.equal(updateRepository({ VOICESTUDIO_UPDATE_REPOSITORY: 'example/Voice.Studio_2' }), 'example/Voice.Studio_2');
});

test('none builds without an update feed', () => {
  assert.equal(updateRepository({ VOICESTUDIO_UPDATE_REPOSITORY: 'none' }), null);
  assert.equal(updateRepository({ VOICESTUDIO_UPDATE_REPOSITORY: 'NONE' }), null);
});

test('anything that is not owner/name is refused, so no URL can be smuggled in', () => {
  for (const bad of [
    'example',
    'example/VoiceStudio/releases',
    'https://evil.example/x',
    'example/..',
    '-example/VoiceStudio',
    'exa mple/VoiceStudio',
    'example/Voice?Studio',
  ]) {
    assert.throws(() => updateRepository({ VOICESTUDIO_UPDATE_REPOSITORY: bad }), /owner\/name/, bad);
  }
});
