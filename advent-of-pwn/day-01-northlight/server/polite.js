// What players type. Names and chat are whatever people care to write, so
// before any of it is shown, anything rude in it is starred out.

import { RegExpMatcher, TextCensor, englishDataset, englishRecommendedTransformers, asteriskCensorStrategy } from 'obscenity';

const matcher = new RegExpMatcher({ ...englishDataset.build(), ...englishRecommendedTransformers });
const censor = new TextCensor().setStrategy(asteriskCensorStrategy());

export function polite(text) {
  const said = String(text ?? '');
  try { return censor.applyTo(said, matcher.getAllMatches(said)); } catch (err) { return said; }
}

// The events that carry a player's own words to the page.
export function tidy(evt) {
  switch (evt.e) {
    case 'init': case 'pinfo': return { ...evt, name: polite(evt.name) };
    case 'chat': return { ...evt, name: polite(evt.name), text: polite(evt.text) };
    case 'dialog': return evt.d ? { ...evt, d: { ...evt.d, who: polite(evt.d.who), text: polite(evt.d.text) } } : evt;
    case 'tick': return evt.fx.some((fx) => fx[0] === 'say') ? { ...evt, fx: evt.fx.map((fx) => (fx[0] === 'say' ? ['say', fx[1], polite(fx[2])] : fx)) } : evt;
    default: return evt;
  }
}
