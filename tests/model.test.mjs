import assert from 'node:assert/strict';
import test from 'node:test';
import {matches} from '../web/model.mjs';
test('separates similarly named records by date, practice and stage', () => {
  const row = {text:'bell communications case about reviews',year:'2015',practice:'Reviews and ratings',stage:'Agreement'};
  const query = {q:'Reviews BELL',year:'2015',practice:'',stage:'Agreement'};
  assert.equal(matches(row,query),true);
  assert.equal(matches(row,{...query,year:'2019'}),false);
  assert.equal(matches(row,{...query,q:'unlisted'}),false);
});
test('accepts unaccented names, straight apostrophes and amounts without separators', async () => {
  const {normalize} = await import('../web/model.mjs');
  const row = {text:normalize('Éric · Leon’s · $310,000')};
  assert.ok(matches(row,{q:"Eric Leon's 310000"}));
});

test('shared comparisons restore at most two distinct, published cases in input order', async () => {
  const {comparisonIds} = await import('../web/model.mjs');
  const available = new Set(['a', 'b', 'c']);
  assert.deepEqual(comparisonIds(null, available), []);
  assert.deepEqual(comparisonIds('wrong,c,,c,b,a', available), ['c', 'b']);
  assert.deepEqual(comparisonIds('a,a', available), ['a']);
});
