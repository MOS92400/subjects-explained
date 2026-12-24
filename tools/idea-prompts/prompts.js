// SCAMPER: seven ways to change something that already exists.
const PROMPTS = [
  ["Substitute", ["What if {x} was made of something else?", "Who else could use {x} in place of the usual person?"]],
  ["Combine", ["Mix {x} with something in your kitchen. What do you get?", "What if {x} did two jobs at the same time?"]],
  ["Adapt", ["Who had the same problem as {x} long ago? What did they do?", "How would nature make {x}?"]],
  ["Modify", ["Make {x} ten times bigger, then ten times smaller. What changes?", "What if {x} was slow on purpose?"]],
  ["Put to another use", ["What could {x} be used for when it is broken?", "How would a child play with {x}?"]],
  ["Eliminate", ["Take away the most important part of {x}. Can it still work?", "What if {x} had no instructions at all?"]],
  ["Reverse", ["What if the customer made {x} and you used it?", "Do the steps of {x} in the opposite order. What happens?"]]
];
// Returns one prompt for each letter, in order. pick(n) gives a number from 0 to n - 1.
function round(thing, pick = n => Math.floor(Math.random() * n)) {
  const x = thing.trim() || "a chair";
  return PROMPTS.map(([name, list]) => ({ name, text: list[pick(list.length)].replace("{x}", () => x) }));
}
if (typeof module !== "undefined") module.exports = { PROMPTS, round };
