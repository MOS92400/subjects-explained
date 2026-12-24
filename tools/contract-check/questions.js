// The questions in order. bad: the answer that stops you. The text describes the common law approach.
const QUESTIONS = [
  { part: "Offer", q: "Did one side propose clear terms, ready to be bound if the other says yes?", bad: "no", why: "An advert or a price tag usually only invites people to make an offer. Vague words such as 'a good price' are not enough either." },
  { part: "Offer", q: "Was the offer still open when the other side answered?", bad: "no", why: "An offer ends if it is withdrawn, refused, or too old. A counter-offer also ends it." },
  { part: "Acceptance", q: "Did the other side accept exactly the same terms?", bad: "no", why: "Changing the price, the date or the quantity makes a counter-offer. The first offer is gone." },
  { part: "Acceptance", q: "Was the acceptance communicated?", bad: "no", why: "Silence is normally not acceptance, even if the offer says 'if I hear nothing, we have a deal'." },
  { part: "Consideration", q: "Does each side give or promise something?", bad: "no", why: "A promise to make a gift is usually not a contract, unless it is made in a deed. The two values don't have to be equal." },
  { part: "Intention", q: "Did both sides want the agreement to be legally binding?", bad: "no", why: "Between friends and family the law often presumes no. In business it presumes yes. Both can be proved wrong." },
  { part: "Capacity", q: "Are both sides adults who can understand what they sign?", bad: "no", why: "Contracts with minors, or with people who couldn't understand, often can't be enforced against them. There are exceptions, for example for basic needs." },
  { part: "Real consent", q: "Was there a false statement, a threat or unfair pressure?", bad: "yes", why: "The contract may exist, but the victim can often cancel it." },
  { part: "Legal purpose", q: "Is the purpose illegal?", bad: "yes", why: "Courts normally don't enforce an agreement to do something illegal." }
];
// answers: "yes", "no" or "unsure" for each question so far.
function check(answers) {
  const problems = [], open = [];
  answers.forEach((a, i) => { if (a === QUESTIONS[i].bad) problems.push(QUESTIONS[i]); else if (a === "unsure") open.push(QUESTIONS[i]); });
  return { done: answers.length === QUESTIONS.length, problems, open };
}
if (typeof module !== "undefined") module.exports = { QUESTIONS, check };
