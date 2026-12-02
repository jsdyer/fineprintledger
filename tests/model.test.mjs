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
